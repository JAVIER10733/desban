from __future__ import annotations

from typing import Protocol


class Notifier(Protocol):
    async def enviar(self, *, destino: str, asunto: str, cuerpo: str) -> bool: ...


class NotifierGroup(Protocol):
    async def avisar_agente(self, asunto: str, cuerpo: str) -> bool: ...
    async def avisar_cliente(
        self, *, cliente_destino: str, asunto: str, cuerpo: str
    ) -> bool: ...