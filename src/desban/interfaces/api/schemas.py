from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from desban.domain.entities.numero import TipoNumero
from desban.domain.value_objects.estado import EstadoNombre
from desban.domain.value_objects.motivo import Motivo
from desban.domain.value_objects.semaforo import Color


class IntakeRequest(BaseModel):
    nombre_cliente: str = Field(min_length=1, max_length=120)
    canal_contacto: str = Field(min_length=1, max_length=60)
    telefono: str = Field(min_length=7, max_length=20)
    motivo: Motivo
    tipo_numero: TipoNumero = TipoNumero.PERSONAL
    operadora: str | None = Field(default=None, max_length=60)
    apelaciones_previas: int = Field(default=0, ge=0, le=10)
    historial_baneos: int = Field(default=0, ge=0, le=50)
    baneo_definitivo: bool = False
    ya_negado: bool = False
    titularidad_documentada: bool = False


class IntakeResponse(BaseModel):
    caso_id: uuid.UUID
    creado: bool
    estado: EstadoNombre
    semaforo: Color | None


class CasoResponse(BaseModel):
    id: uuid.UUID
    numero_id: uuid.UUID
    motivo: Motivo
    estado: EstadoNombre
    semaforo: Color | None
    precio_centavos: int
    apelaciones_previas: int
    reembolso_pct: int
    plantilla_version: str | None
    creado_en: datetime
    actualizado_en: datetime
    cerrado_en: datetime | None
    reembolso_aplicable_centavos: int


class ApelacionRequest(BaseModel):
    canal: str = Field(pattern="^(APP|EMAIL|BSP)$")
    contexto: dict = Field(default_factory=dict)


class CierreRequest(BaseModel):
    resultado: str = Field(pattern="^(GANADO|PERDIDO|MIGRACION)$")


class CierreResponse(BaseModel):
    caso_id: uuid.UUID
    estado_final: str
    reembolso_centavos: int


class MetricasResponse(BaseModel):
    total_casos: int
    por_color: dict[str, int]
    tiempo_medio_horas: float
    tasa_exito_global: float
    tasa_exito_por_color: dict[str, float]
    reembolso_total_centavos: int
    reembolso_pct_promedio: float


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str