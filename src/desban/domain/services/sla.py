from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from desban.domain.entities.caso import Caso
from desban.domain.value_objects.estado import EstadoNombre


@dataclass(frozen=True)
class DictamenSLA:
    requiere_alerta: bool
    permite_reintento: bool
    requiere_cierre_automatico: bool
    horas_sin_actividad: float


class SLA:
    def __init__(
        self,
        alerta_h: int = 24,
        reintento_h: int = 72,
        cierre_h: int = 168,
    ) -> None:
        if alerta_h <= 0 or reintento_h <= 0 or cierre_h <= 0:
            raise ValueError("umbrales SLA deben ser positivos")
        self._alerta_td = timedelta(hours=alerta_h)
        self._reintento_td = timedelta(hours=reintento_h)
        self._cierre_td = timedelta(hours=cierre_h)

    def evaluar(self, caso: Caso, ahora: datetime) -> DictamenSLA:
        estado = caso.estado.nombre
        base = caso.actualizado_en
        delta = ahora - base
        horas = delta.total_seconds() / 3600.0

        requiere_alerta = (
            estado == EstadoNombre.CLASIFICADO and delta >= self._alerta_td
        )
        permite_reintento = (
            estado == EstadoNombre.EN_ESPERA
            and delta >= self._reintento_td
            and caso.apelaciones_previas < 1
        )
        requiere_cierre = (
            estado in (EstadoNombre.APELADO, EstadoNombre.EN_ESPERA)
            and delta >= self._cierre_td
        )
        return DictamenSLA(
            requiere_alerta=requiere_alerta,
            permite_reintento=permite_reintento,
            requiere_cierre_automatico=requiere_cierre,
            horas_sin_actividad=horas,
        )