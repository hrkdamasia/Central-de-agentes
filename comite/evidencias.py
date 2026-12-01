"""Registro de evidências: todo dado coletado vira um registro rastreável.

Cada evidência guarda fonte, endpoint, parâmetros, valor extraído, horário UTC
da coleta e o hash SHA-256 da resposta bruta. Agentes e relatórios citam o ID
(`EV-000001`) em vez de copiar números soltos — é a base da regra
"não inventar dados".
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ESQUEMA = """
CREATE TABLE IF NOT EXISTS evidencias (
    seq           INTEGER PRIMARY KEY AUTOINCREMENT,
    id            TEXT UNIQUE NOT NULL,
    ferramenta    TEXT NOT NULL,
    fonte         TEXT NOT NULL,
    endpoint      TEXT NOT NULL,
    parametros    TEXT NOT NULL,
    valor         TEXT NOT NULL,
    coletado_em   TEXT NOT NULL,
    hash_resposta TEXT NOT NULL,
    solicitado_por TEXT NOT NULL
);
"""


def agora_utc() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


@dataclass(frozen=True)
class Evidencia:
    id: str
    ferramenta: str
    fonte: str
    endpoint: str
    parametros: dict[str, Any]
    valor: Any
    coletado_em: datetime
    hash_resposta: str
    solicitado_por: str

    def idade_minutos(self, referencia: datetime | None = None) -> float:
        referencia = referencia or agora_utc()
        return (referencia - self.coletado_em).total_seconds() / 60


class RegistroEvidencias:
    """Armazena evidências em SQLite (arquivo ou memória)."""

    def __init__(self, caminho: str | Path = ":memory:") -> None:
        if caminho != ":memory:":
            Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        self._con = sqlite3.connect(str(caminho))
        self._con.executescript(ESQUEMA)

    def registrar(self, *, ferramenta: str, fonte: str, endpoint: str,
                  parametros: dict[str, Any] | None, valor: Any,
                  resposta_bruta: bytes, solicitado_por: str = "SISTEMA",
                  coletado_em: datetime | None = None) -> Evidencia:
        coletado_em = coletado_em or agora_utc()
        hash_resp = "sha256:" + hashlib.sha256(resposta_bruta).hexdigest()
        parametros = parametros or {}
        with self._con:
            cur = self._con.execute(
                "INSERT INTO evidencias (id, ferramenta, fonte, endpoint, parametros,"
                " valor, coletado_em, hash_resposta, solicitado_por)"
                " VALUES ('pendente', ?, ?, ?, ?, ?, ?, ?, ?)",
                (ferramenta, fonte, endpoint, json.dumps(parametros, sort_keys=True),
                 json.dumps(valor, sort_keys=True, default=str),
                 coletado_em.isoformat(), hash_resp, solicitado_por))
            ev_id = f"EV-{cur.lastrowid:06d}"
            self._con.execute("UPDATE evidencias SET id = ? WHERE seq = ?",
                              (ev_id, cur.lastrowid))
        return Evidencia(ev_id, ferramenta, fonte, endpoint, parametros, valor,
                         coletado_em, hash_resp, solicitado_por)

    def obter(self, ev_id: str) -> Evidencia | None:
        linha = self._con.execute(
            "SELECT id, ferramenta, fonte, endpoint, parametros, valor, coletado_em,"
            " hash_resposta, solicitado_por FROM evidencias WHERE id = ?",
            (ev_id,)).fetchone()
        if linha is None:
            return None
        return Evidencia(linha[0], linha[1], linha[2], linha[3], json.loads(linha[4]),
                         json.loads(linha[5]), datetime.fromisoformat(linha[6]),
                         linha[7], linha[8])

    def existe(self, ev_id: str) -> bool:
        return self.obter(ev_id) is not None

    def listar(self) -> list[Evidencia]:
        ids = [l[0] for l in self._con.execute("SELECT id FROM evidencias ORDER BY seq")]
        return [e for e in (self.obter(i) for i in ids) if e is not None]

    def fechar(self) -> None:
        self._con.close()
