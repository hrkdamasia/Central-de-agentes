"""Carteira simulada (fase A). Aplica as regras do perfil de risco em código.

Nenhuma operação real é executada: os valores são fictícios e servem para
validar as recomendações antes de usar dinheiro de verdade.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .formato import brl


class RegraViolada(ValueError):
    """Operação recusada por violar uma regra do perfil de risco."""


@dataclass
class Posicao:
    id: str
    simbolo: str
    coingecko_id: str
    quantidade: float
    preco_entrada_brl: float
    valor_investido_brl: float     # inclui a taxa de compra
    stop_brl: float
    alvos_brl: list[float]
    aberta_em: str
    evidencia_preco: str
    origem: str = "manual"
    nota: str = ""

    def valor_atual(self, preco_brl: float) -> float:
        return self.quantidade * preco_brl

    def resultado_pct(self, preco_brl: float) -> float:
        return (self.valor_atual(preco_brl) / self.valor_investido_brl - 1) * 100


@dataclass
class Carteira:
    modo: str
    moeda: str
    capital_inicial: float
    caixa: float
    pico_patrimonio: float
    posicoes: list[Posicao] = field(default_factory=list)
    historico: list[dict[str, Any]] = field(default_factory=list)

    # ---------- persistência ----------
    @classmethod
    def carregar(cls, caminho: str | Path) -> "Carteira":
        with open(caminho, encoding="utf-8") as f:
            bruto = json.load(f)
        bruto["posicoes"] = [Posicao(**p) for p in bruto.get("posicoes", [])]
        return cls(**bruto)

    def salvar(self, caminho: str | Path) -> None:
        dados = asdict(self)
        Path(caminho).write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n",
                                 encoding="utf-8")

    # ---------- consultas ----------
    def patrimonio(self, precos_brl: dict[str, float]) -> float:
        return self.caixa + sum(p.valor_atual(precos_brl[p.coingecko_id])
                                for p in self.posicoes)

    def queda_do_pico_pct(self, patrimonio: float) -> float:
        pico = max(self.pico_patrimonio, self.capital_inicial)
        return max(0.0, (1 - patrimonio / pico) * 100)

    def atualizar_pico(self, patrimonio: float) -> None:
        self.pico_patrimonio = max(self.pico_patrimonio, patrimonio)

    # ---------- operações simuladas ----------
    def comprar(self, *, simbolo: str, coingecko_id: str, valor_brl: float,
                preco_brl: float, stop_brl: float, alvos_brl: list[float],
                perfil: dict[str, Any], evidencia_preco: str,
                precos_brl: dict[str, float], origem: str = "manual",
                nota: str = "") -> Posicao:
        taxa = perfil["taxa_estimada_por_lado_pct"] / 100
        patrimonio = self.patrimonio(precos_brl)
        if self.queda_do_pico_pct(patrimonio) >= perfil["freio_perda_pct"]:
            raise RegraViolada("freio de perda ativo: carteira caiu "
                               f"{perfil['freio_perda_pct']}% ou mais do pico; revise antes de comprar")
        if len(self.posicoes) >= perfil["posicoes_abertas_max"]:
            raise RegraViolada(f"limite de {perfil['posicoes_abertas_max']} posições abertas atingido")
        if valor_brl <= 0 or valor_brl > self.caixa:
            raise RegraViolada(f"valor inválido ou maior que o caixa ({brl(self.caixa)})")
        caixa_min = patrimonio * perfil["caixa_minimo_pct"] / 100
        if self.caixa - valor_brl < caixa_min - 1e-9:
            raise RegraViolada(f"caixa ficaria abaixo do mínimo de {brl(caixa_min)} "
                               f"({perfil['caixa_minimo_pct']}%)")
        if not stop_brl < preco_brl:
            raise RegraViolada("stop precisa ficar abaixo do preço de entrada")
        if not alvos_brl or any(a <= preco_brl for a in alvos_brl):
            raise RegraViolada("informe ao menos um alvo, todos acima do preço de entrada")
        quantidade = valor_brl * (1 - taxa) / preco_brl
        perda_no_stop = valor_brl - quantidade * stop_brl * (1 - taxa)
        risco_max = patrimonio * perfil["risco_maximo_por_operacao_pct"] / 100
        if perda_no_stop > risco_max + 1e-9:
            raise RegraViolada(f"perda no stop seria {brl(perda_no_stop)}, acima do limite de "
                               f"{brl(risco_max)} ({perfil['risco_maximo_por_operacao_pct']}% do patrimônio)")
        primeiro_alvo_liquido = quantidade * min(alvos_brl) * (1 - taxa) - valor_brl
        if primeiro_alvo_liquido <= 0:
            raise RegraViolada("o primeiro alvo não cobre as taxas de compra e venda")

        pos = Posicao(id=uuid.uuid4().hex[:8], simbolo=simbolo.upper(),
                      coingecko_id=coingecko_id, quantidade=quantidade,
                      preco_entrada_brl=preco_brl, valor_investido_brl=valor_brl,
                      stop_brl=stop_brl, alvos_brl=sorted(alvos_brl),
                      aberta_em=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                      evidencia_preco=evidencia_preco, origem=origem, nota=nota)
        self.caixa -= valor_brl
        self.posicoes.append(pos)
        self.historico.append({"tipo": "compra", "posicao": pos.id, "simbolo": pos.simbolo,
                               "valor_brl": valor_brl, "preco_brl": preco_brl,
                               "em": pos.aberta_em, "evidencia": evidencia_preco})
        return pos

    def vender(self, *, posicao_id: str, preco_brl: float, perfil: dict[str, Any],
               evidencia_preco: str, fracao: float = 1.0, motivo: str = "") -> float:
        """Vende a fração indicada da posição. Retorna o valor líquido recebido."""
        pos = next((p for p in self.posicoes if p.id == posicao_id), None)
        if pos is None:
            raise RegraViolada(f"posição {posicao_id} não encontrada")
        if not 0 < fracao <= 1:
            raise RegraViolada("fração deve estar entre 0 e 1")
        taxa = perfil["taxa_estimada_por_lado_pct"] / 100
        qtd = pos.quantidade * fracao
        recebido = qtd * preco_brl * (1 - taxa)
        custo = pos.valor_investido_brl * fracao
        self.caixa += recebido
        if fracao >= 1 - 1e-9:
            self.posicoes.remove(pos)
        else:
            pos.quantidade -= qtd
            pos.valor_investido_brl -= custo
        self.historico.append({"tipo": "venda", "posicao": pos.id, "simbolo": pos.simbolo,
                               "fracao": fracao, "preco_brl": preco_brl,
                               "recebido_brl": recebido, "resultado_brl": recebido - custo,
                               "motivo": motivo,
                               "em": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                               "evidencia": evidencia_preco})
        return recebido
