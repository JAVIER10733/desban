from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class Cliente:
    id: uuid.UUID
    nombre: str
    canal_contacto: str
    creado_en: datetime = field(default_factory=datetime.utcnow)

    @classmethod
    def nuevo(cls, nombre: str, canal_contacto: str) -> "Cliente":
        if not nombre or not nombre.strip():
            raise ValueError("nombre requerido")
        if not canal_contacto or not canal_contacto.strip():
            raise ValueError("canal_contacto requerido")
        return cls(
            id=uuid.uuid4(),
            nombre=nombre.strip(),
            canal_contacto=canal_contacto.strip(),
        )