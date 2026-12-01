"""Filtro do universo de ativos analisáveis (camadas e critérios eliminatórios)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Candidato:
    coingecko_id: str
    simbolo: str
    nome: str
    rank: int
    camada: str           # "nucleo" | "grandes" | "medias"
    volume_usd: float
    variacao_24h_pct: float | None
    variacao_7d_pct: float | None


def parece_stablecoin(item: dict[str, Any]) -> bool:
    preco = item.get("current_price") or 0
    var7 = item.get("price_change_percentage_7d_in_currency")
    return abs(preco - 1) < 0.02 and var7 is not None and abs(var7) < 1.0


def filtrar(mercados: list[dict[str, Any]], config: dict[str, Any],
            ids_nucleo: set[str]) -> tuple[list[Candidato], list[tuple[str, str]]]:
    """Retorna (candidatos aprovados, [(id, motivo da exclusão)])."""
    regras = config["universo"]
    permitidas = set(config["perfil"]["camadas_permitidas"])
    excluir = set(regras["excluir_ids"])
    aprovados: list[Candidato] = []
    excluidos: list[tuple[str, str]] = []
    for item in mercados:
        cid, rank = item["id"], item.get("market_cap_rank") or 10_000
        if cid in ids_nucleo:
            camada = "nucleo"
        elif rank <= regras["top_n"]:
            camada = "grandes"
        elif rank <= 100:
            camada = "medias"
        else:
            continue
        if cid in excluir:
            excluidos.append((cid, "lista de exclusão (stablecoin/embrulhado/token de corretora)"))
            continue
        if parece_stablecoin(item):
            excluidos.append((cid, "comportamento de stablecoin"))
            continue
        if camada not in permitidas:
            excluidos.append((cid, f"camada '{camada}' não liberada para o perfil"))
            continue
        volume = float(item.get("total_volume") or 0)
        if camada != "nucleo" and volume < regras["volume_minimo_usd"]:
            excluidos.append((cid, f"volume 24h US$ {volume/1e6:.0f} mi abaixo do mínimo"))
            continue
        aprovados.append(Candidato(cid, str(item["symbol"]).upper(), item["name"], rank,
                                   camada, volume,
                                   item.get("price_change_percentage_24h_in_currency"),
                                   item.get("price_change_percentage_7d_in_currency")))
    return aprovados, excluidos
