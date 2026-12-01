"""Carregamento da configuração (config/config.json)."""

from __future__ import annotations

import json
from datetime import timedelta, timezone, tzinfo
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent.parent
CONFIG_PADRAO = RAIZ / "config" / "config.json"


def carregar(caminho: str | Path | None = None) -> dict[str, Any]:
    caminho = Path(caminho) if caminho else CONFIG_PADRAO
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def caminho_projeto(relativo: str) -> Path:
    p = Path(relativo)
    return p if p.is_absolute() else RAIZ / p


def fuso(config: dict[str, Any]) -> tzinfo:
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(config.get("fuso_horario", "America/Sao_Paulo"))
    except Exception:  # sem base de fusos instalada
        return timezone(timedelta(hours=-3), "BRT")
