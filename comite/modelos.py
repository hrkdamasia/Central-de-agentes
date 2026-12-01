"""Estruturas de dados compartilhadas."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class Candle:
    abertura_em: datetime   # UTC
    abertura: float
    maxima: float
    minima: float
    fechamento: float
    volume: float


@dataclass(frozen=True)
class Coletado(Generic[T]):
    """Um dado coletado junto com o ID da evidência que o comprova."""
    valor: T
    evidencia_id: str
    fonte: str
    coletado_em: datetime
