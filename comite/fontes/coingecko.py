"""CoinGecko: preços, variação, capitalização e volume (API pública)."""

from __future__ import annotations

from typing import Any

from ..evidencias import RegistroEvidencias
from ..http import obter_json
from ..modelos import Coletado

BASE = "https://api.coingecko.com/api/v3"
FONTE = "CoinGecko"


def interpretar_precos(dados: dict[str, Any]) -> dict[str, dict[str, float]]:
    """{'bitcoin': {'brl': .., 'usd': .., 'brl_24h_change': ..}} → mesmo formato, só floats."""
    saida: dict[str, dict[str, float]] = {}
    for moeda_id, campos in dados.items():
        saida[moeda_id] = {k: float(v) for k, v in campos.items() if v is not None}
    return saida


def precos(registro: RegistroEvidencias, ids: list[str],
           moedas: tuple[str, ...] = ("brl", "usd"),
           solicitado_por: str = "SISTEMA") -> Coletado[dict[str, dict[str, float]]]:
    endpoint = f"{BASE}/simple/price"
    params = {"ids": ",".join(ids), "vs_currencies": ",".join(moedas),
              "include_24hr_change": "true", "include_last_updated_at": "true"}
    resp = obter_json(endpoint, params)
    valor = interpretar_precos(resp.dados)
    ev = registro.registrar(ferramenta="coingecko.precos", fonte=FONTE, endpoint=endpoint,
                            parametros=params, valor=valor, resposta_bruta=resp.corpo,
                            solicitado_por=solicitado_por)
    return Coletado(valor, ev.id, FONTE, ev.coletado_em)


def interpretar_mercados(dados: list[dict[str, Any]]) -> list[dict[str, Any]]:
    campos = ("id", "symbol", "name", "market_cap_rank", "current_price", "market_cap",
              "total_volume", "fully_diluted_valuation", "circulating_supply",
              "total_supply", "price_change_percentage_24h_in_currency",
              "price_change_percentage_7d_in_currency")
    return [{c: item.get(c) for c in campos} for item in dados]


def mercados(registro: RegistroEvidencias, quantidade: int = 50, moeda: str = "usd",
             solicitado_por: str = "SISTEMA") -> Coletado[list[dict[str, Any]]]:
    endpoint = f"{BASE}/coins/markets"
    params = {"vs_currency": moeda, "order": "market_cap_desc", "per_page": quantidade,
              "page": 1, "price_change_percentage": "24h,7d"}
    resp = obter_json(endpoint, params)
    valor = interpretar_mercados(resp.dados)
    ev = registro.registrar(ferramenta="coingecko.mercados", fonte=FONTE, endpoint=endpoint,
                            parametros=params, valor=valor, resposta_bruta=resp.corpo,
                            solicitado_por=solicitado_por)
    return Coletado(valor, ev.id, FONTE, ev.coletado_em)
