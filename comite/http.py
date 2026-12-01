"""Cliente HTTP mínimo (biblioteca padrão) com tentativas e tempo limite."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

USER_AGENT = "central-de-agentes/0.1 (+monitor de dados publicos)"


class ErroFonte(RuntimeError):
    """Falha ao obter dados de uma fonte externa."""


@dataclass(frozen=True)
class Resposta:
    url: str
    corpo: bytes
    dados: Any


def obter_json(url: str, params: dict[str, Any] | None = None, *,
               tentativas: int = 3, tempo_limite: float = 20.0) -> Resposta:
    """Faz GET e decodifica JSON. Levanta ErroFonte após esgotar as tentativas."""
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    pedido = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                                  "Accept": "application/json"})
    ultimo_erro: Exception | None = None
    for tentativa in range(tentativas):
        try:
            with urllib.request.urlopen(pedido, timeout=tempo_limite) as resp:
                corpo = resp.read()
            return Resposta(url=url, corpo=corpo, dados=json.loads(corpo))
        except urllib.error.HTTPError as erro:
            ultimo_erro = erro
            # 4xx (exceto 429) não melhora com nova tentativa
            if 400 <= erro.code < 500 and erro.code != 429:
                break
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as erro:
            ultimo_erro = erro
        if tentativa < tentativas - 1:
            time.sleep(2 ** tentativa)
    raise ErroFonte(f"falha ao consultar {url}: {ultimo_erro}")
