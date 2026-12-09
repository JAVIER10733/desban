from __future__ import annotations

import uuid

from desban.domain.ports.repos import AuditoriaRepository, CasoRepository
from desban.domain.value_objects.estado import EstadoNombre


class ReintentoNoPermitidoError(Exception):
    pass


class Seguimiento:
    def __init__(
        self,
        casos: CasoRepository,
        auditoria: AuditoriaRepository,
    ) -> None:
        self._casos = casos
        self._auditoria = auditoria

    async def reintentar(self, caso_id: uuid.UUID) -> None:
        caso = await self._casos.obtener(caso_id)
        if caso is None:
            from desban.application.use_cases.clasificar import CasoNoEncontradoError
            raise CasoNoEncontradoError(f"caso {caso_id} no existe")
        if caso.reintento_usado:
            raise ReintentoNoPermitidoError("solo se permite un reintento por caso")
        caso.transitar(EstadoNombre.REINTENTADO)
        await self._casos.guardar(caso)
        await self._auditoria.append(
            caso_id=caso.id,
            autor="sistema",
            accion="REINTENTAR",
            payload={"apelaciones_previas": caso.apelaciones_previas},
        )

    async def marcar_en_espera(self, caso_id: uuid.UUID) -> None:
        caso = await self._casos.obtener(caso_id)
        if caso is None:
            from desban.application.use_cases.clasificar import CasoNoEncontradoError
            raise CasoNoEncontradoError(f"caso {caso_id} no existe")
        caso.transitar(EstadoNombre.EN_ESPERA)
        await self._casos.guardar(caso)
        await self._auditoria.append(
            caso_id=caso.id,
            autor="sistema",
            accion="EN_ESPERA",
            payload={},
        )