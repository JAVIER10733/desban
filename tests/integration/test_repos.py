from __future__ import annotations

import uuid
from datetime import datetime

import pytest

from desban.domain.entities.caso import Caso
from desban.domain.value_objects.estado import Estado, EstadoNombre
from desban.domain.value_objects.motivo import Motivo


class _FakeRepo:
    def __init__(self) -> None:
        self._store: dict[uuid.UUID, Caso] = {}

    async def guardar(self, caso: Caso) -> None:
        self._store[caso.id] = caso

    async def obtener(self, caso_id: uuid.UUID) -> Caso | None:
        return self._store.get(caso_id)


@pytest.mark.asyncio
async def test_repo_guarda_y_recupera() -> None:
    repo = _FakeRepo()
    caso = Caso(
        id=uuid.uuid4(),
        numero_id=uuid.uuid4(),
        motivo=Motivo.VOLUMEN,
        estado=Estado(EstadoNombre.NUEVO),
        semaforo=None,
        precio_centavos=0,
        apelaciones_previas=0,
        reembolso_pct=0,
        plantilla_version=None,
        historial_baneos=0,
        creado_en=datetime.utcnow(),
        actualizado_en=datetime.utcnow(),
    )
    await repo.guardar(caso)
    obtenido = await repo.obtener(caso.id)
    assert obtenido is not None
    assert obtenido.id == caso.id