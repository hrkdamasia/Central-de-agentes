"""Checagem periódica (3x ao dia), sem IA.

Coleta dados, calcula indicadores, avalia a carteira simulada e gera alertas.
Quando uma fonte falha, o fato é registrado e nada é estimado no lugar.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable

from . import alertas as A
from .carteira import Carteira
from .evidencias import RegistroEvidencias, agora_utc
from .fontes import binance, coingecko, kraken, sentimento
from .http import ErroFonte
from .indicadores import resumo_tecnico
from .modelos import Candle, Coletado
from .universo import Candidato, filtrar


@dataclass
class Fontes:
    """Pontos de coleta. Substituíveis em testes."""
    precos: Callable[..., Coletado] = coingecko.precos
    mercados: Callable[..., Coletado] = coingecko.mercados
    candles_binance: Callable[..., Coletado] = binance.candles
    candles_kraken: Callable[..., Coletado] = kraken.candles
    fear_greed: Callable[..., Coletado] = sentimento.fear_greed


@dataclass
class AtivoMonitorado:
    simbolo: str
    coingecko_id: str
    camada: str
    preco_brl: float | None = None
    preco_usd: float | None = None
    variacao_24h_pct: float | None = None
    tecnico: dict[str, Any] | None = None
    fonte_tecnico: str | None = None
    evidencias: list[str] = field(default_factory=list)
    motivo_sem_tecnico: str | None = None


@dataclass
class EstadoPosicao:
    id: str
    simbolo: str
    preco_brl: float
    valor_atual_brl: float
    resultado_pct: float
    stop_brl: float
    alvos_brl: list[float]


@dataclass
class Relatorio:
    gerado_em: datetime
    nucleo: list[AtivoMonitorado]
    radar: list[AtivoMonitorado]
    posicoes: list[EstadoPosicao]
    patrimonio_brl: float | None
    caixa_brl: float
    queda_do_pico_pct: float | None
    sentimento: dict[str, Any] | None
    alertas: list[A.Alerta]
    falhas: list[str]
    excluidos_universo: list[tuple[str, str]]

    @property
    def acionar_comite(self) -> bool:
        return any(a.nivel == "ALTA" for a in self.alertas)


def somente_fechados(candles: list[Candle], agora: datetime,
                     duracao: timedelta = timedelta(days=1)) -> list[Candle]:
    return [c for c in candles if c.abertura_em + duracao <= agora]


def _tecnico(fontes: Fontes, registro: RegistroEvidencias, par_binance: str | None,
             par_kraken: str | None, agora: datetime, falhas: list[str], simbolo: str,
             historico_minimo: int = 0) -> tuple[dict[str, Any] | None, str | None,
                                                 list[str], float | None, str | None]:
    """Retorna (resumo técnico, fonte, evidências, preço ao vivo, motivo de exclusão).

    Histórico curto não é falha de coleta: é critério do universo (motivo de exclusão).
    """
    tentativas = []
    if par_binance:
        tentativas.append(("binance", lambda: fontes.candles_binance(registro, par_binance)))
    if par_kraken:
        tentativas.append(("kraken", lambda: fontes.candles_kraken(registro, par_kraken)))
    for nome, coletar in tentativas:
        try:
            col = coletar()
        except (ErroFonte, KeyError, ValueError, StopIteration) as erro:
            falhas.append(f"{simbolo}: candles {nome} indisponíveis ({erro})")
            continue
        fechados = somente_fechados(col.valor, agora)
        if len(fechados) < max(historico_minimo, 2):
            return (None, None, [col.evidencia_id], None,
                    f"histórico de {len(fechados)} dias em {nome} (mínimo {historico_minimo})")
        preco_vivo = col.valor[-1].fechamento if col.valor else None
        return resumo_tecnico(fechados), col.fonte, [col.evidencia_id], preco_vivo, None
    return None, None, [], None, "sem candles disponíveis"


def executar_checagem(config: dict[str, Any], carteira: Carteira,
                      registro: RegistroEvidencias, fontes: Fontes | None = None,
                      agora: datetime | None = None, incluir_radar: bool = True) -> Relatorio:
    fontes = fontes or Fontes()
    agora = agora or agora_utc()
    regras = config["alertas"]
    alertas: list[A.Alerta] = []
    falhas: list[str] = []

    # 1. Sentimento
    sent = None
    try:
        col = fontes.fear_greed(registro)
        sent = dict(col.valor, evidencia=col.evidencia_id)
        alertas += A.alerta_sentimento(col.valor["valor"], regras, col.evidencia_id)
    except (ErroFonte, KeyError, ValueError) as erro:
        falhas.append(f"Fear & Greed indisponível ({erro})")

    # 2. Universo (ranking, volume, variações)
    nucleo_cfg = config["ativos_nucleo"]
    ids_nucleo = {a["coingecko_id"] for a in nucleo_cfg}
    candidatos: list[Candidato] = []
    excluidos: list[tuple[str, str]] = []
    if incluir_radar:
        try:
            col = fontes.mercados(registro, 60)
            candidatos, excluidos = filtrar(col.valor, config, ids_nucleo)
        except (ErroFonte, KeyError, ValueError) as erro:
            falhas.append(f"ranking de mercado indisponível ({erro})")

    # 3. Preços em BRL/USD (núcleo + radar + posições)
    radar_cands = [c for c in candidatos if c.camada != "nucleo"]
    ids = list(dict.fromkeys([a["coingecko_id"] for a in nucleo_cfg]
                             + [c.coingecko_id for c in radar_cands]
                             + [p.coingecko_id for p in carteira.posicoes]))
    precos: dict[str, dict[str, float]] = {}
    ev_precos = None
    try:
        col = fontes.precos(registro, ids)
        precos, ev_precos = col.valor, col.evidencia_id
    except (ErroFonte, KeyError, ValueError) as erro:
        falhas.append(f"preços CoinGecko indisponíveis ({erro})")

    def montar(simbolo: str, cid: str, camada: str, par_b: str | None, par_k: str | None,
               hist_min: int = 0) -> AtivoMonitorado:
        ativo = AtivoMonitorado(simbolo, cid, camada)
        p = precos.get(cid, {})
        ativo.preco_brl, ativo.preco_usd = p.get("brl"), p.get("usd")
        ativo.variacao_24h_pct = p.get("brl_24h_change")
        if ev_precos and p:
            ativo.evidencias.append(ev_precos)
        tec, fonte, evs, preco_vivo, motivo = _tecnico(fontes, registro, par_b, par_k,
                                                       agora, falhas, simbolo, hist_min)
        ativo.tecnico, ativo.fonte_tecnico, ativo.motivo_sem_tecnico = tec, fonte, motivo
        ativo.evidencias += evs
        if preco_vivo and ativo.preco_usd:
            alertas.extend(A.alerta_divergencia(simbolo, ativo.preco_usd, "CoinGecko",
                                                preco_vivo, fonte or "exchange", regras,
                                                tuple(ativo.evidencias)))
        return ativo

    # 4. Núcleo (BTC, ETH)
    nucleo = [montar(a["simbolo"], a["coingecko_id"], "nucleo", a.get("binance"),
                     a.get("kraken")) for a in nucleo_cfg]
    for at in nucleo:
        if at.tecnico is None and at.motivo_sem_tecnico:
            falhas.append(f"{at.simbolo}: sem dados técnicos ({at.motivo_sem_tecnico})")
    for at in nucleo:
        alertas += A.alertas_mercado(at.simbolo, at.variacao_24h_pct, at.tecnico, regras,
                                     tuple(at.evidencias))

    # 5. Radar (grandes que passaram nos filtros)
    radar: list[AtivoMonitorado] = []
    hist_min = config["universo"]["historico_minimo_dias"]
    for c in radar_cands:
        at = montar(c.simbolo, c.coingecko_id, c.camada, f"{c.simbolo}USDT", None, hist_min)
        if at.tecnico is None:
            excluidos.append((c.coingecko_id, at.motivo_sem_tecnico or "sem dados técnicos"))
            continue
        radar.append(at)
        # no radar, só movimentos fortes e cruzamentos viram alerta
        alertas += [x for x in A.alertas_mercado(at.simbolo, at.variacao_24h_pct, at.tecnico,
                                                 regras, tuple(at.evidencias))
                    if x.nivel == "ALTA"]

    # 6. Carteira simulada
    estados: list[EstadoPosicao] = []
    precos_brl = {cid: v["brl"] for cid, v in precos.items() if "brl" in v}
    patrimonio = queda = None
    faltando = [p.simbolo for p in carteira.posicoes if p.coingecko_id not in precos_brl]
    if faltando:
        falhas.append(f"sem preço para posições: {', '.join(faltando)} — carteira não avaliada")
    else:
        for p in carteira.posicoes:
            preco = precos_brl[p.coingecko_id]
            estados.append(EstadoPosicao(p.id, p.simbolo, preco, p.valor_atual(preco),
                                         p.resultado_pct(preco), p.stop_brl, p.alvos_brl))
            alertas += A.alertas_posicao(p.simbolo, preco, p.stop_brl, p.alvos_brl, regras,
                                         ev_precos or "")
        patrimonio = carteira.patrimonio(precos_brl)
        queda = carteira.queda_do_pico_pct(patrimonio)
        freio = config["perfil"]["freio_perda_pct"]
        if queda >= freio:
            alertas.append(A.Alerta("ALTA", "freio_de_perda",
                                    f"Carteira {queda:.1f}% abaixo do pico (limite {freio}%). "
                                    "Novas compras suspensas até revisão.",
                                    (ev_precos or "",)))

    if falhas:
        alertas.append(A.Alerta("MEDIA", "dados_indisponiveis",
                                f"{len(falhas)} falha(s) de coleta. Nenhum dado foi estimado "
                                "no lugar; itens afetados ficam sem avaliação."))

    return Relatorio(agora, nucleo, radar, estados, patrimonio, carteira.caixa, queda, sent,
                     A.ordenar(alertas), falhas, excluidos)
