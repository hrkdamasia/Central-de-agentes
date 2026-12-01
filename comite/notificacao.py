"""Envio da mensagem curta: Telegram (se configurado) ou saída padrão."""

from __future__ import annotations

import json
import os
import urllib.request

LIMITE_TELEGRAM = 4000


def telegram_configurado() -> bool:
    return bool(os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID"))


def enviar_telegram(texto: str) -> None:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    corpo = json.dumps({"chat_id": os.environ["TELEGRAM_CHAT_ID"],
                        "text": texto[:LIMITE_TELEGRAM],
                        "disable_web_page_preview": True}).encode()
    pedido = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage",
                                    data=corpo, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=20) as resp:
        resultado = json.loads(resp.read())
    if not resultado.get("ok"):
        raise RuntimeError(f"Telegram recusou a mensagem: {resultado}")


def enviar(texto: str) -> str:
    """Envia e retorna o canal usado."""
    if telegram_configurado():
        enviar_telegram(texto)
        return "telegram"
    print(texto)
    return "terminal"
