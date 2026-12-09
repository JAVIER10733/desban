from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class CanalApelacion(str, Enum):
    APP = "APP"
    EMAIL = "EMAIL"
    BSP = "BSP"


class ResultadoApelacion(str, Enum):
    PENDIENTE = "PENDIENTE"
    ACEPTADA = "ACEPTADA"
    NEGADA = "NEGADA"


@dataclass
class Apelacion:
    id: uuid.UUID
    caso_id: uuid.UUID
    canal: CanalApelacion
    texto: str
    plantilla_version: str
    enviada_en: datetime = field(default_factory=datetime.utcnow)
    resultado: ResultadoApelacion = ResultadoApelacion.PENDIENTE

    @classmethod
    def nueva(
        cls,
        caso_id: uuid.UUID,
        canal: CanalApelacion,
        texto: str,
        plantilla_version: str,
    ) -> "Apelacion":
        if not texto or not texto.strip():
            raise ValueError("texto de apelación requerido")
        if not plantilla_version:
            raise ValueError("plantilla_version requerida")
        return cls(
            id=uuid.uuid4(),
            caso_id=caso_id,
            canal=canal,
            texto=texto.strip(),
            plantilla_version=plantilla_version,
        )

    def resolver(self, resultado: ResultadoApelacion) -> None:
        self.resultado = resultado