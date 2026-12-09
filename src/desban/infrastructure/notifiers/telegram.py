from __future__ import annotations

import httpx

from desban.domain.ports.notifier import Notifier


class TelegramNotifier(Notifier):
    def __init__(self, bot_token: str, chat_id: str) -> None:
        self._token = bot_token
        self._chat_id = chat_id

    async def enviar(self, *, destino: str, asunto: str, cuerpo: str) -> bool:
        if not self._token or not self._chat_id:
            return False
        url = f"https://api.telegram.org/bot{self._token}/sendMessage"
        texto = f"*{asunto}*\n{cuerpo}"
        async with httpx.AsyncClient(timeout=10) as client:
            try:
                resp = await client.post(
                    url,
                    json={"chat_id": destino or self._chat_id, "text": texto},
                )
                return resp.status_code == 200
            except httpx.HTTPError:
                return False