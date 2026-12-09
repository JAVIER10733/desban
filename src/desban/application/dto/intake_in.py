from __future__ import annotations

from pydantic import BaseModel, Field

from desban.domain.entities.numero import TipoNumero
from desban.domain.value_objects.motivo import Motivo


class IntakeIn(BaseModel):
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