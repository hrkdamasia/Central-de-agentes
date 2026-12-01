"""Formatação de números no padrão brasileiro."""

from __future__ import annotations


def _br(txt: str) -> str:
    return txt.replace(",", "X").replace(".", ",").replace("X", ".")


def brl(v: float | None) -> str:
    if v is None:
        return "indisponível"
    return "R$ " + _br(f"{v:,.2f}" if v >= 1 else f"{v:,.6f}")


def pct(v: float | None, sinal: bool = True) -> str:
    if v is None:
        return "n/d"
    return _br(f"{v:+.1f}%" if sinal else f"{v:.1f}%")
