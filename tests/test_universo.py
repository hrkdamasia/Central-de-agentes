from comite.fontes.coingecko import interpretar_mercados
from comite.universo import filtrar


def test_filtro_com_dados_reais(fixture_json, config):
    mercados = interpretar_mercados(fixture_json("coingecko_markets.json"))
    aprovados, excluidos = filtrar(mercados, config, {"bitcoin", "ethereum"})
    ids = {c.coingecko_id for c in aprovados}
    assert {"bitcoin", "ethereum"} <= ids
    assert not ids & {"tether", "usd-coin", "dai", "ethena-usde"}
    assert all(c.camada in ("nucleo", "grandes") for c in aprovados)
    assert all(c.volume_usd >= 200e6 for c in aprovados if c.camada == "grandes")
    motivos = dict(excluidos)
    assert "camada 'medias'" in motivos.get("near", "")


def test_stablecoin_desconhecida_e_detectada(config):
    item = {"id": "nova-usd", "symbol": "nusd", "name": "Nova USD", "market_cap_rank": 15,
            "current_price": 1.001, "total_volume": 5e8,
            "price_change_percentage_7d_in_currency": 0.05}
    aprovados, excluidos = filtrar([item], config, set())
    assert not aprovados and excluidos[0][1] == "comportamento de stablecoin"
