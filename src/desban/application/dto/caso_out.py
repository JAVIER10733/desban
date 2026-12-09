from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel

from desban.domain.value_objects.estado import EstadoNombre
from desban.domain.value_objects.motivo import Motivo
from desban.domain.value_objects.semaforo import Color


class CasoOut(BaseModel):
    id: uuid.UUID
    numero_id: uuid.UUID
    motivo: Motivo
    estado: EstadoNombre
    semaforo: Color | None
    precio_centavos: int
    apelaciones_previas: int
    reembolso_pct: int
    plantilla_version: str | None
    historial_baneos: int
    creado_en: datetime
    actualizado_en: datetime
    cerrado_en: datetime | None
    reembolso_aplicable_centavos: int