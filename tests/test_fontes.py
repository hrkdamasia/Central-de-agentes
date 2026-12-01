import pytest

from comite.fontes import binance, coingecko, kraken, sentimento
from comite.http import ErroFonte


def test_coingecko_precos(fixture_json):
    v = coingecko.interpretar_precos(fixture_json("coingecko_simple.json"))
    assert v["bitcoin"]["brl"] > 0 and "usd" in v["ethereum"]


def test_coingecko_mercados(fixture_json):
    v = coingecko.interpretar_mercados(fixture_json("coingecko_markets.json"))
    assert v[0]["id"] == "bitcoin" and v[0]["market_cap_rank"] == 1


def test_binance_candles(fixture_json):
    c = binance.interpretar_candles(fixture_json("binance_btc.json"))
    assert len(c) == 250
    assert all(x.minima <= x.fechamento <= x.maxima for x in c)
    assert c[0].abertura_em < c[-1].abertura_em


def test_kraken_candles(fixture_json):
    c = kraken.interpretar_candles(fixture_json("kraken_btc.json"))
    assert len(c) > 300 and c[-1].fechamento > 0


def test_kraken_erro():
    with pytest.raises(ErroFonte):
        kraken.interpretar_candles({"error": ["EQuery:Unknown asset pair"], "result": {}})


def test_fear_greed(fixture_json):
    v = sentimento.interpretar(fixture_json("fng.json"))
    assert 0 <= v["valor"] <= 100 and "valor_anterior" in v
