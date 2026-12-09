from __future__ import annotations

from collections.abc import AsyncIterator

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from desban.config import Settings, get_settings
from desban.domain.ports.repos import (
    AuditoriaRepository,
    CasoRepository,
    ClienteRepository,
    NumeroRepository,
)
from desban.domain.services.clasificador import Clasificador
from desban.domain.services.pricing import Pricing
from desban.infrastructure.db.repositories.auditoria import SqlaAuditoriaRepository
from desban.infrastructure.db.repositories.casos import SqlaCasoRepository
from desban.infrastructure.db.repositories.clientes import SqlaClienteRepository
from desban.infrastructure.db.repositories.numeros import SqlaNumeroRepository
from desban.infrastructure.security.crypto import AESGCMCripto


def get_session_factory(request: Request) -> async_sessionmaker[AsyncSession]:
    return request.app.state.session_factory


async def get_session(
    factory: async_sessionmaker[AsyncSession] = Depends(get_session_factory),
) -> AsyncIterator[AsyncSession]:
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_caso_repo(
    session: AsyncSession = Depends(get_session),
) -> CasoRepository:
    return SqlaCasoRepository(session)


async def get_cliente_repo(
    session: AsyncSession = Depends(get_session),
) -> ClienteRepository:
    return SqlaClienteRepository(session)


async def get_numero_repo(
    session: AsyncSession = Depends(get_session),
) -> NumeroRepository:
    return SqlaNumeroRepository(session)


async def get_auditoria_repo(
    session: AsyncSession = Depends(get_session),
) -> AuditoriaRepository:
    return SqlaAuditoriaRepository(session)


def get_clasificador() -> Clasificador:
    return Clasificador()


def get_pricing(settings: Settings = Depends(get_settings)) -> Pricing:
    return Pricing(
        verde_centavos=settings.precio_verde_centavos,
        amarillo_centavos=settings.precio_amarillo_centavos,
        rojo_centavos=settings.precio_rojo_centavos,
        reembolso_verde_pct=settings.reembolso_verde_pct,
        reembolso_amarillo_pct=settings.reembolso_amarillo_pct,
        reembolso_rojo_pct=settings.reembolso_rojo_pct,
    )


def get_cripto(settings: Settings = Depends(get_settings)) -> AESGCMCripto:
    return AESGCMCripto(settings.crypto_key_hex, settings.crypto_salt)