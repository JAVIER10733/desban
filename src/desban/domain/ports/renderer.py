from __future__ import annotations

from typing import Protocol


class Renderer(Protocol):
    async def render(self, plantilla: str, contexto: dict) -> str: ...