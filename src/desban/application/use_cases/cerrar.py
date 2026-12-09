from __future__ import annotations

import uuid
from enum import Enum

from desban.domain.ports.repos import AuditoriaRepository, CasoRepository
from desban.domain.value_objects.estado import EstadoNombre


class ResultadoCierre(str, Enum):
    GANADO = "GANADO"
    PERDIDO = "PERDIDO"
    MIGRACION = "MIGRACION"


class CasoYaCerradoError(Exception):
    pass


class CerrarCaso:
    def __init__(
        self,
        casos: CasoRepository,
        auditoria: AuditoriaRepository,
    ) -> None:
        self._casos = casos
        self._auditoria = auditoria

    async def execute(
        self, caso_id: uuid.UUID, resultado: ResultadoCierre
    ) -> dict:
        caso = await self._casos.obtener(caso_id)
        if caso is None:
            from desban.application.use_cases.clasificar import CasoNoEncontradoError
            raise CasoNoEncontradoError(f"caso {caso_id} no existe")
        if caso.estado.es_terminal:
            raise CasoYaCerradoError(
                f"caso {caso_id} ya está en estado terminal {caso.estado.nombre.value}"
            )

        destino = {
            ResultadoCierre.GANADO: EstadoNombre.GANADO,
            ResultadoCierre.PERDIDO: EstadoNombre.PERDIDO,
            ResultadoCierre.MIGRACION: EstadoNombre.MIGRACION,
        }[resultado]
        caso.transitar(destino)
        reembolso = caso.calcular_reembolso_centavos()
        await self._casos.guardar(caso)
        await self._auditoria.append(
            caso_id=caso.id,
            autor="sistema",
            accion="CERRAR",
            payload={
                "resultado": resultado.value,
                "reembolso_centavos": reembolso,
            },
        )
        return {
            "caso_id": caso.id,
            "estado_final": caso.estado.nombre.value,
            "reembolso_centavos": reembolso,
        }