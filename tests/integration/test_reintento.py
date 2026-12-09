from __future__ import annotations

import uuid

import pytest

from desban.application.use_cases.seguimiento import (
    ReintentoNoPermitidoError,
    Seguimiento,
)
from desban.domain.entities.caso import Caso
from desban.domain.ports.repos import AuditoriaRepository, CasoRepository
from desban.domain.value_objects.estado import Estado, EstadoNombre
from desban.domain.value_objects.motivo import Motivo


class _MemCaso(CasoRepository):
    def __init__(self, caso: Caso) -> None:
        self._c = caso

    async def guardar(self, caso: Caso) -> None:
        self._c = caso

    async def obtener(self, caso_id: uuid.UUID) -> Caso | None:
        return self._c if self._c.id == caso_id else None

    async def buscar_por_numero(self, numero_id: uuid.UUID) -> list[Caso]:
        return []

    async def casos_abiertos_por_hash(self, telefono_hash: str) -> list[Caso]:
        return []

    async def listar(self, **_: object) -> list[Caso]:
        return [self._c]


class _MemAud(AuditoriaRepository):
    def __init__(self) -> None:
        self.rows: list[dict] = []

    async def append(self, *, caso_id: uuid.UUID, autor: str, accion: str, payload: dict) -> None:
        self.rows.append({"accion": accion})


def _caso_en_espera() -> Caso:
    c = Caso.nuevo(numero_id=uuid.uuid4(), motivo=Motivo.VOLUMEN)
    c.transitar(EstadoNombre.CLASIFICADO)
    c.transitar(EstadoNombre.APELADO)
    c.transitar(EstadoNombre.EN_ESPERA)
    return c


@pytest.mark.asyncio
async def test_reintento_unica_vez() -> None:
    caso = _caso_en_espera()
    uc = Seguimiento(_MemCaso(caso), _MemAud())
    await uc.reintentar(caso.id)
    with pytest.raises(ReintentoNoPermitidoError):
        await uc.reintentar(caso.id)


@pytest.mark.asyncio
async def test_cerrar_dos_veces_falla() -> None:
    from desban.application.use_cases.cerrar import (
        CasoYaCerradoError,
        CerrarCaso,
        ResultadoCierre,
    )

    caso = _caso_en_espera()
    uc = CerrarCaso(_MemCaso(caso), _MemAud())
    await uc.execute(caso.id, ResultadoCierre.PERDIDO)
    with pytest.raises(CasoYaCerradoError):
        await uc.execute(caso.id, ResultadoCierre.PERDIDO)