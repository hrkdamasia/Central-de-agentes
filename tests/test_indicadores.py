from datetime import datetime, timedelta, timezone

import pytest

from comite.indicadores import (atr, classificar_tendencia, ema, macd, resumo_tecnico,
                                rsi, sma, true_range)
from comite.modelos import Candle


def candles_de(fechamentos, amplitude=2.0):
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    return [Candle(base + timedelta(days=i), f, f + amplitude / 2, f - amplitude / 2, f, 100.0)
            for i, f in enumerate(fechamentos)]


def test_sma_simples():
    assert sma([1, 2, 3, 4, 5], 3) == [None, None, 2.0, 3.0, 4.0]


def test_ema_inicia_pela_media_e_segue_formula():
    s = ema([1, 2, 3, 4, 5], 3)
    assert s[:2] == [None, None]
    assert s[2] == pytest.approx(2.0)
    assert s[3] == pytest.approx(4 * 0.5 + 2.0 * 0.5)
    assert s[4] == pytest.approx(5 * 0.5 + 3.0 * 0.5)


def test_rsi_extremos():
    subindo = list(range(1, 31))
    caindo = list(range(30, 0, -1))
    assert rsi(subindo)[-1] == pytest.approx(100.0)
    assert rsi(caindo)[-1] == pytest.approx(0.0)
    assert rsi([10.0] * 20)[-1] == pytest.approx(50.0)


def test_rsi_alternado_fica_no_meio():
    serie = [10, 11] * 20
    assert 40 < rsi(serie)[-1] < 60


def test_rsi_calculo_manual_periodo_2():
    # deltas: +1, +1, -1 ; médias iniciais g=1, p=0 -> 100 ; depois g=0.5, p=0.5 -> 50
    assert rsi([1, 2, 3, 2], 2) == [None, None, 100.0, pytest.approx(50.0)]


def test_true_range_considera_gap():
    c = candles_de([10, 20], amplitude=2)
    # segundo candle: máx 21, mín 19, fechamento anterior 10 -> TR = 11
    assert true_range(c) == [2.0, 11.0]


def test_atr_amplitude_constante():
    assert atr(candles_de([100.0] * 30, amplitude=4), 14)[-1] == pytest.approx(4.0)


def test_macd_serie_constante_zero():
    linha, sinal, hist = macd([50.0] * 60)
    assert linha[-1] == pytest.approx(0.0)
    assert sinal[-1] == pytest.approx(0.0)
    assert hist[-1] == pytest.approx(0.0)
    assert linha[24] is None and linha[25] is not None


@pytest.mark.parametrize("preco,mm50,mm200,esperado", [
    (110, 100, 90, "alta"), (110, 90, 100, "recuperacao"),
    (80, 90, 100, "baixa"), (80, 100, 90, "correcao"),
    (95, 100, 90, "lateral"), (95, None, 90, "sem_dados"),
])
def test_classificar_tendencia(preco, mm50, mm200, esperado):
    assert classificar_tendencia(preco, mm50, mm200) == esperado


def test_resumo_com_candles_reais(fixture_json):
    from comite.fontes.binance import interpretar_candles
    candles = interpretar_candles(fixture_json("binance_btc.json"))
    r = resumo_tecnico(candles)
    assert r["candles"] == 250
    assert 0 <= r["rsi14"] <= 100
    assert r["minima_30d"] <= r["fechamento"] <= r["maxima_30d"]
    assert r["mm200"] is not None and r["atr_pct"] > 0
