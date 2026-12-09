from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from desban.domain.entities.numero import Numero, TipoNumero
from desban.domain.ports.repos import NumeroRepository
from desban.infrastructure.db.models import NumeroModel


class SqlaNumeroRepository(NumeroRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def guardar(self, numero: Numero) -> None:
        self._s.add(
            NumeroModel(
                id=numero.id,
                cliente_id=numero.cliente_id,
                telefono_cifrado=numero.telefono_cifrado,
                telefono_hash=numero.telefono_hash,
                pais=numero.pais,
                operadora=numero.operadora,
                tipo=numero.tipo.value,
            )
        )
        await self._s.flush()

    async def obtener(self, numero_id: uuid.UUID) -> Numero | None:
        stmt = select(NumeroModel).where(NumeroModel.id == numero_id)
        result = await self._s.execute(stmt)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return self._to_domain(model)

    async def buscar_por_hash(self, telefono_hash: str) -> Numero | None:
        stmt = select(NumeroModel).where(NumeroModel.telefono_hash == telefono_hash)
        result = await self._s.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model else None

    @staticmethod
    def _to_domain(model: NumeroModel) -> Numero:
        return Numero(
            id=model.id,
            cliente_id=model.cliente_id,
            telefono=_TelefonoLaz(model.pais),  # type: ignore[arg-type]
            telefono_cifrado=model.telefono_cifrado,
            telefono_hash=model.telefono_hash,
            pais=model.pais,
            operadora=model.operadora,
            tipo=TipoNumero(model.tipo),
        )


class _TelefonoLaz:
    """Proxy mínimo: el dominio solo usa .pais desde aquí."""

    def __init__(self, pais: str) -> None:
        self.pais = pais

    @property
    def valor(self) -> str:
        return ""