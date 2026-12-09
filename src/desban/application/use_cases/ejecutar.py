from __future__ import annotations

import uuid

from desban.domain.entities.apelacion import Apelacion, CanalApelacion
from desban.domain.ports.renderer import Renderer
from desban.domain.ports.repos import AuditoriaRepository, CasoRepository
from desban.domain.value_objects.estado import EstadoNombre


class EjecutarApelacion:
    def __init__(
        self,
        casos: CasoRepository,
        auditoria: AuditoriaRepository,
        renderer: Renderer,
    ) -> None:
        self._casos = casos
        self._auditoria = auditoria
        self._renderer = renderer

    async def execute(
        self,
        caso_id: uuid.UUID,
        canal: CanalApelacion,
        contexto: dict,
    ) -> Apelacion:
        caso = await self._casos.obtener(caso_id)
        if caso is None:
            from desban.application.use_cases.clasificar import CasoNoEncontradoError
            raise CasoNoEncontradoError(f"caso {caso_id} no existe")
        if caso.semaforo is None:
            raise ValueError("caso debe estar clasificado antes de apelar")

        plantilla = caso.motivo.plantilla
        version = f"{plantilla}-v1"
        texto = await self._renderer.render(
            f"apelaciones/{plantilla}.md.j2",
            {"caso": caso, **contexto},
        )
        apelacion = Apelacion.nueva(
            caso_id=caso.id,
            canal=canal,
            texto=texto,
            plantilla_version=version,
        )
        caso.registrar_apelacion(apelacion)
        caso.plantilla_version = version
        caso.transitar(EstadoNombre.APELADO)
        await self._casos.guardar(caso)
        await self._auditoria.append(
            caso_id=caso.id,
            autor="agente",
            accion="APELAR",
            payload={
                "canal": canal.value,
                "plantilla_version": version,
                "longitud_texto": len(texto),
            },
        )
        return apelacion