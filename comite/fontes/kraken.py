"""Kraken — API pública de candles. Usada como segunda fonte (conferência)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from ..evidencias import RegistroEvidencias
from ..http import ErroFonte, obter_json
from ..modelos import Candle, Coletado

BASE = "https://api.kraken.com/0/public"
FONTE = "Kraken"
INTERVALOS = {"1d": 1440, "4h": 240, "1h": 60}


def interpretar_candles(dados: dict[str, Any]) -> list[Candle]:
    if dados.get("error"):
        raise ErroFonte(f"Kraken retornou erro: {dados['error']}")
    resultado = dados["result"]
    chave = next(k for k in resultado if k != "last")
    # [tempo, abertura, máxima, mínima, fechamento, vwap, volume, negócios]
    return [Candle(datetime.fromtimestamp(int(l[0]), tz=timezone.utc),
                   float(l[1]), float(l[2]), float(l[3]), float(l[4]), float(l[6]))
            for l in resultado[chave]]


def candles(registro: RegistroEvidencias, par: str, intervalo: str = "1d",
            solicitado_por: str = "SISTEMA") -> Coletado[list[Candle]]:
    endpoint = f"{BASE}/OHLC"
    params = {"pair": par, "interval": INTERVALOS[intervalo]}
    resp = obter_json(endpoint, params)
    lista = interpretar_candles(resp.dados)
    resumo = {"par": par, "intervalo": intervalo, "quantidade": len(lista),
              "ultimo_fechamento": lista[-1].fechamento if lista else None,
              "ultimo_candle_utc": lista[-1].abertura_em.isoformat() if lista else None}
    ev = registro.registrar(ferramenta="kraken.candles", fonte=FONTE, endpoint=endpoint,
                            parametros=params, valor=resumo, resposta_bruta=resp.corpo,
                            solicitado_por=solicitado_por)
    return Coletado(lista, ev.id, FONTE, ev.coletado_em)
