"""Regras de alerta do monitoramento (determinísticas)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .formato import brl, pct

ORDEM = {"ALTA": 0, "MEDIA": 1, "INFO": 2}


@dataclass(frozen=True)
class Alerta:
    nivel: str          # ALTA | MEDIA | INFO
    tipo: str
    mensagem: str
    evidencias: tuple[str, ...] = field(default_factory=tuple)


def alertas_posicao(simbolo: str, preco: float, stop: float, alvos: list[float],
                    regras: dict[str, Any], evidencia: str) -> list[Alerta]:
    saida: list[Alerta] = []
    ev = (evidencia,)
    if preco <= stop:
        saida.append(Alerta("ALTA", "stop_atingido",
                            f"{simbolo}: preço {brl(preco)} atingiu o stop ({brl(stop)}). "
                            "Pela estratégia, encerrar a posição.", ev))
    elif (preco / stop - 1) * 100 <= regras["distancia_stop_pct"]:
        saida.append(Alerta("MEDIA", "perto_do_stop",
                            f"{simbolo}: preço a {pct((preco / stop - 1) * 100, False)} do stop "
                            f"({brl(stop)}).", ev))
    for i, alvo in enumerate(sorted(alvos), start=1):
        if preco >= alvo:
            saida.append(Alerta("ALTA", "alvo_atingido",
                                f"{simbolo}: alvo {i} ({brl(alvo)}) atingido. "
                                "Avaliar realização de lucro.", ev))
        elif (1 - preco / alvo) * 100 <= regras["distancia_alvo_pct"]:
            saida.append(Alerta("INFO", "perto_do_alvo",
                                f"{simbolo}: a {pct((1 - preco / alvo) * 100, False)} do alvo {i} "
                                f"({brl(alvo)}).", ev))
    return saida


def alertas_mercado(simbolo: str, variacao_24h: float | None, tecnico: dict[str, Any] | None,
                    regras: dict[str, Any], evidencias: tuple[str, ...]) -> list[Alerta]:
    saida: list[Alerta] = []
    if variacao_24h is not None and abs(variacao_24h) >= regras["movimento_forte_24h_pct"]:
        direcao = "alta" if variacao_24h > 0 else "queda"
        saida.append(Alerta("ALTA", "movimento_forte",
                            f"{simbolo}: {direcao} forte de {pct(variacao_24h)} em 24h.",
                            evidencias))
    if tecnico:
        cruz = tecnico.get("cruzou_mm200")
        if cruz in ("para_cima", "para_baixo"):
            sentido = "acima" if cruz == "para_cima" else "abaixo"
            saida.append(Alerta("ALTA", "cruzamento_mm200",
                                f"{simbolo}: fechou {sentido} da média de 200 dias "
                                "(mudança de tendência de longo prazo).", evidencias))
        r = tecnico.get("rsi14")
        if r is not None and r <= regras["rsi_sobrevendido"]:
            saida.append(Alerta("INFO", "rsi_sobrevendido",
                                f"{simbolo}: RSI {r:.0f} (sobrevendido).", evidencias))
        elif r is not None and r >= regras["rsi_sobrecomprado"]:
            saida.append(Alerta("INFO", "rsi_sobrecomprado",
                                f"{simbolo}: RSI {r:.0f} (sobrecomprado).", evidencias))
    return saida


def alerta_sentimento(valor: int, regras: dict[str, Any], evidencia: str) -> list[Alerta]:
    if valor <= regras["medo_extremo_ate"]:
        return [Alerta("MEDIA", "medo_extremo",
                       f"Fear & Greed em {valor} (medo extremo). Historicamente fase de "
                       "oportunidades e também de quedas adicionais.", (evidencia,))]
    if valor >= regras["ganancia_extrema_desde"]:
        return [Alerta("MEDIA", "ganancia_extrema",
                       f"Fear & Greed em {valor} (ganância extrema). Risco maior de correção.",
                       (evidencia,))]
    return []


def alerta_divergencia(simbolo: str, preco_a: float, fonte_a: str, preco_b: float,
                       fonte_b: str, regras: dict[str, Any],
                       evidencias: tuple[str, ...]) -> list[Alerta]:
    dif = abs(preco_a / preco_b - 1) * 100
    if dif > regras["divergencia_fontes_pct"]:
        return [Alerta("MEDIA", "divergencia_fontes",
                       f"{simbolo}: preço diverge {pct(dif, False)} entre {fonte_a} e {fonte_b}. "
                       "Dados tratados como incertos.", evidencias)]
    return []


def ordenar(alertas: list[Alerta]) -> list[Alerta]:
    return sorted(alertas, key=lambda a: ORDEM.get(a.nivel, 9))
