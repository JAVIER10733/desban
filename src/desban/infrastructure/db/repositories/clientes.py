from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from desban.domain.entities.cliente import Cliente
from desban.domain.ports.repos import ClienteRepository
from desban.infrastructure.db.models import ClienteModel


class SqlaClienteRepository(ClienteRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def guardar(self, cliente: Cliente) -> None:
        stmt = select(ClienteModel).where(ClienteModel.id == cliente.id)
        result = await self._s.execute(stmt)
        model = result.scalar_one_or_none()
        if model is None:
            self._s.add(
                ClienteModel(
                    id=cliente.id,
                    nombre=cliente.nombre,
                    canal_contacto=cliente.canal_contacto,
                    creado_en=cliente.creado_en,
                )
            )
            await self._s.flush()

    async def obtener(self, cliente_id: uuid.UUID) -> Cliente | None:
        stmt = select(ClienteModel).where(ClienteModel.id == cliente_id)
        result = await self._s.execute(stmt)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return Cliente(
            id=model.id,
            nombre=model.nombre,
            canal_contacto=model.canal_contacto,
            creado_en=model.creado_en,
        )