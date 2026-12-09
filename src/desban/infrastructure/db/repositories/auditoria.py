from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from desban.domain.ports.repos import AuditoriaRepository
from desban.infrastructure.db.models import AuditoriaModel


class SqlaAuditoriaRepository(AuditoriaRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def append(
        self,
        *,
        caso_id: uuid.UUID,
        autor: str,
        accion: str,
        payload: dict,
    ) -> None:
        self._s.add(
            AuditoriaModel(
                caso_id=caso_id,
                autor=autor,
                accion=accion,
                payload=payload or {},
                en=datetime.now(timezone.utc),
            )
        )
        await self._s.flush()