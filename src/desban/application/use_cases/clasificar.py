from __future__ import annotations

import uuid

from desban.domain.entities.caso import Caso
from desban.domain.ports.repos import AuditoriaRepository, CasoRepository
from desban.domain.services.clasificador import Clasificador
from desban.domain.services.pricing import Pricing
from desban.domain.value_objects.estado import EstadoNombre


class CasoNoEncontradoError(LookupError):
    pass


class ClasificarCaso:
    def __init__(
        self,
        casos: CasoRepository,
        auditoria: AuditoriaRepository,
        clasificador: Clasificador,
        pricing: Pricing,
    ) -> None:
        self._casos = casos
        self._auditoria = auditoria
        self._clasificador = clasificador
        self._pricing = pricing

    async def execute(self, caso_id: uuid.UUID) -> Caso:
        caso = await self._casos.obtener(caso_id)
        if caso is None:
            raise CasoNoEncontradoError(f"caso {caso_id} no existe")

        resultado = self._clasificador.aplicar(
            caso,
            baneo_definitivo=caso.baneo_definitivo,
            ya_negado=caso.ya_negado,
            titularidad_documentada=caso.titularidad_documentada,
        )
        tarifa = self._pricing.tarifa(resultado.color)
        caso.asignar_semaforo(
            semaforo=Clasificador.a_semaforo(resultado.color),
            precio_centavos=tarifa.precio_centavos,
            reembolso_pct=tarifa.reembolso_pct,
        )
        caso.transitar(destino=EstadoNombre.CLASIFICADO)
        await self._casos.guardar(caso)
        await self._auditoria.append(
            caso_id=caso.id,
            autor="sistema",
            accion="CLASIFICAR",
            payload={
                "color": resultado.color.value,
                "precio_centavos": tarifa.precio_centavos,
                "reembolso_pct": tarifa.reembolso_pct,
            },
        )
        return caso