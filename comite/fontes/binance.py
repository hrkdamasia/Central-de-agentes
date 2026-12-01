"""Binance — espelho público de dados de mercado (data-api.binance.vision).

Apenas leitura de candles. Nenhuma chave, nenhuma ordem.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from ..evidencias import RegistroEvidencias
from ..http import obter_json
from ..modelos import Candle, Coletado

BASE = "https://data-api.binance.vision/api/v3"
FONTE = "Binance (dados públicos)"


def interpretar_candles(dados: list[list[Any]]) -> list[Candle]:
    return [Candle(datetime.fromtimestamp(l[0] / 1000, tz=timezone.utc),
                   float(l[1]), float(l[2]), float(l[3]), float(l[4]), float(l[5]))
            for l in dados]


def candles(registro: RegistroEvidencias, par: str, intervalo: str = "1d",
            limite: int = 400, solicitado_por: str = "SISTEMA") -> Coletado[list[Candle]]:
    endpoint = f"{BASE}/klines"
    params = {"symbol": par, "interval": intervalo, "limit": limite}
    resp = obter_json(endpoint, params)
    lista = interpretar_candles(resp.dados)
    resumo = {"par": par, "intervalo": intervalo, "quantidade": len(lista),
              "ultimo_fechamento": lista[-1].fechamento if lista else None,
              "ultimo_candle_utc": lista[-1].abertura_em.isoformat() if lista else None}
    ev = registro.registrar(ferramenta="binance.candles", fonte=FONTE, endpoint=endpoint,
                            parametros=params, valor=resumo, resposta_bruta=resp.corpo,
                            solicitado_por=solicitado_por)
    return Coletado(lista, ev.id, FONTE, ev.coletado_em)
