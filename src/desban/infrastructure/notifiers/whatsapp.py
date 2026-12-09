from __future__ import annotations

import httpx

from desban.domain.ports.notifier import Notifier


class WhatsAppCloudNotifier(Notifier):
    def __init__(self, token: str, phone_number_id: str) -> None:
        self._token = token
        self._phone = phone_number_id

    async def enviar(self, *, destino: str, asunto: str, cuerpo: str) -> bool:
        if not self._token or not self._phone:
            return False
        url = f"https://graph.facebook.com/v19.0/{self._phone}/messages"
        headers = {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
        }
        payload = {
            "messaging_product": "whatsapp",
            "to": destino,
            "type": "text",
            "text": {"body": f"{asunto}\n\n{cuerpo}"},
        }
        async with httpx.AsyncClient(timeout=10) as client:
            try:
                resp = await client.post(url, headers=headers, json=payload)
                return resp.status_code in (200, 201)
            except httpx.HTTPError:
                return False