"""Indicadores técnicos calculados de forma determinística (sem IA).

Todas as funções devolvem listas alinhadas com a entrada; posições sem dados
suficientes ficam como None.
"""

from __future__ import annotations

from typing import Optional, Sequence

from .modelos import Candle

Serie = list[Optional[float]]


def sma(valores: Sequence[float], periodo: int) -> Serie:
    saida: Serie = [None] * len(valores)
    soma = 0.0
    for i, v in enumerate(valores):
        soma += v
        if i >= periodo:
            soma -= valores[i - periodo]
        if i >= periodo - 1:
            saida[i] = soma / periodo
    return saida


def ema(valores: Sequence[float], periodo: int) -> Serie:
    """Média móvel exponencial, iniciada pela média simples do primeiro período."""
    saida: Serie = [None] * len(valores)
    if len(valores) < periodo:
        return saida
    k = 2 / (periodo + 1)
    atual = sum(valores[:periodo]) / periodo
    saida[periodo - 1] = atual
    for i in range(periodo, len(valores)):
        atual = valores[i] * k + atual * (1 - k)
        saida[i] = atual
    return saida


def rsi(fechamentos: Sequence[float], periodo: int = 14) -> Serie:
    """RSI com suavização de Wilder."""
    saida: Serie = [None] * len(fechamentos)
    if len(fechamentos) <= periodo:
        return saida
    ganhos = perdas = 0.0
    for i in range(1, periodo + 1):
        delta = fechamentos[i] - fechamentos[i - 1]
        ganhos += max(delta, 0.0)
        perdas += max(-delta, 0.0)
    media_g, media_p = ganhos / periodo, perdas / periodo

    def calcular(g: float, p: float) -> float:
        if p == 0:
            return 100.0 if g > 0 else 50.0
        return 100 - 100 / (1 + g / p)

    saida[periodo] = calcular(media_g, media_p)
    for i in range(periodo + 1, len(fechamentos)):
        delta = fechamentos[i] - fechamentos[i - 1]
        media_g = (media_g * (periodo - 1) + max(delta, 0.0)) / periodo
        media_p = (media_p * (periodo - 1) + max(-delta, 0.0)) / periodo
        saida[i] = calcular(media_g, media_p)
    return saida


def macd(fechamentos: Sequence[float], rapida: int = 12, lenta: int = 26,
         sinal: int = 9) -> tuple[Serie, Serie, Serie]:
    """Retorna (linha MACD, linha de sinal, histograma)."""
    e_rapida, e_lenta = ema(fechamentos, rapida), ema(fechamentos, lenta)
    linha: Serie = [a - b if a is not None and b is not None else None
                    for a, b in zip(e_rapida, e_lenta)]
    inicio = next((i for i, v in enumerate(linha) if v is not None), None)
    sinal_s: Serie = [None] * len(fechamentos)
    if inicio is not None:
        validos = [v for v in linha[inicio:] if v is not None]
        for desloc, v in enumerate(ema(validos, sinal)):
            sinal_s[inicio + desloc] = v
    hist: Serie = [a - b if a is not None and b is not None else None
                   for a, b in zip(linha, sinal_s)]
    return linha, sinal_s, hist


def true_range(candles: Sequence[Candle]) -> list[float]:
    trs: list[float] = []
    for i, c in enumerate(candles):
        if i == 0:
            trs.append(c.maxima - c.minima)
        else:
            anterior = candles[i - 1].fechamento
            trs.append(max(c.maxima - c.minima, abs(c.maxima - anterior),
                           abs(c.minima - anterior)))
    return trs


def atr(candles: Sequence[Candle], periodo: int = 14) -> Serie:
    """Average True Range com suavização de Wilder."""
    trs = true_range(candles)
    saida: Serie = [None] * len(trs)
    if len(trs) < periodo:
        return saida
    atual = sum(trs[:periodo]) / periodo
    saida[periodo - 1] = atual
    for i in range(periodo, len(trs)):
        atual = (atual * (periodo - 1) + trs[i]) / periodo
        saida[i] = atual
    return saida


def classificar_tendencia(preco: float, mm50: Optional[float],
                          mm200: Optional[float]) -> str:
    """alta | baixa | correcao | recuperacao | lateral | sem_dados.

    correcao: preço abaixo das duas médias, mas MM50 ainda acima da MM200.
    recuperacao: preço acima das duas médias, mas MM50 ainda abaixo da MM200.
    """
    if mm50 is None or mm200 is None:
        return "sem_dados"
    if preco > mm50 and preco > mm200:
        return "alta" if mm50 >= mm200 else "recuperacao"
    if preco < mm50 and preco < mm200:
        return "baixa" if mm50 <= mm200 else "correcao"
    return "lateral"


def _ultimo(serie: Serie) -> Optional[float]:
    return serie[-1] if serie else None


def resumo_tecnico(candles: Sequence[Candle]) -> dict[str, Optional[float] | str | bool | int]:
    """Resumo do último candle: médias, RSI, MACD, ATR, faixa de 30 dias e tendência."""
    if len(candles) < 2:
        raise ValueError("candles insuficientes para resumo técnico")
    fech = [c.fechamento for c in candles]
    vol = [c.volume for c in candles]
    mm20, mm50, mm200 = sma(fech, 20), sma(fech, 50), sma(fech, 200)
    _, _, hist = macd(fech)
    atr14 = atr(candles, 14)
    ultimo = fech[-1]
    janela = candles[-30:]
    vol_media30 = sum(vol[-31:-1]) / len(vol[-31:-1]) if len(vol) > 1 else None

    m50, m200 = _ultimo(mm50), _ultimo(mm200)
    tendencia = classificar_tendencia(ultimo, m50, m200)

    cruzou_mm200 = None
    if len(mm200) >= 2 and mm200[-1] is not None and mm200[-2] is not None:
        antes = fech[-2] > mm200[-2]
        agora = ultimo > mm200[-1]
        cruzou_mm200 = "para_cima" if (agora and not antes) else (
            "para_baixo" if (antes and not agora) else "nao")

    a = _ultimo(atr14)
    return {
        "candles": len(candles),
        "fechamento": ultimo,
        "mm20": _ultimo(mm20),
        "mm50": m50,
        "mm200": m200,
        "rsi14": _ultimo(rsi(fech, 14)),
        "macd_hist": _ultimo(hist),
        "atr14": a,
        "atr_pct": (a / ultimo * 100) if a else None,
        "maxima_30d": max(c.maxima for c in janela),
        "minima_30d": min(c.minima for c in janela),
        "volume_vs_media30": (vol[-1] / vol_media30) if vol_media30 else None,
        "tendencia": tendencia,
        "cruzou_mm200": cruzou_mm200,
    }
