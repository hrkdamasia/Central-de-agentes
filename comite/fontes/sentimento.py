"""Índice Fear & Greed (alternative.me): 0 = medo extremo, 100 = ganância extrema."""

from __future__ import annotations

from typing import Any

from ..evidencias import RegistroEvidencias
from ..http import obter_json
from ..modelos import Coletado

ENDPOINT = "https://api.alternative.me/fng/"
FONTE = "alternative.me Fear & Greed"


def interpretar(dados: dict[str, Any]) -> dict[str, Any]:
    atual = dados["data"][0]
    saida = {"valor": int(atual["value"]), "classificacao": atual["value_classification"]}
    if len(dados["data"]) > 1:
        saida["valor_anterior"] = int(dados["data"][1]["value"])
    return saida


def fear_greed(registro: RegistroEvidencias,
               solicitado_por: str = "SISTEMA") -> Coletado[dict[str, Any]]:
    params = {"limit": 2}
    resp = obter_json(ENDPOINT, params)
    valor = interpretar(resp.dados)
    ev = registro.registrar(ferramenta="sentimento.fear_greed", fonte=FONTE,
                            endpoint=ENDPOINT, parametros=params, valor=valor,
                            resposta_bruta=resp.corpo, solicitado_por=solicitado_por)
    return Coletado(valor, ev.id, FONTE, ev.coletado_em)
