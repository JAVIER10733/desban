from __future__ import annotations

from desban.domain.ports.notifier import Notifier


class IntakeConversacional:
    """Handler de intake por WhatsApp/Telegram. Delega al notifier."""

    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier

    async def manejar(self, *, origen: str, texto: str) -> str:
        texto_limpio = texto.strip()
        if not texto_limpio:
            return "Envíame el número afectado con código de país."
        if texto_limpio.startswith("+"):
            await self._notifier.enviar(
                destino=origen,
                asunto="Intake recibido",
                cuerpo=f"Registré {texto_limpio}. ¿Cuál es el motivo?",
            )
            return "OK"
        return "Formato no reconocido."