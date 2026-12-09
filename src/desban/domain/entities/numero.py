from __future__ import annotations

import uuid
from dataclasses import dataclass
from enum import Enum

from desban.domain.value_objects.telefono import Telefono


class TipoNumero(str, Enum):
    PERSONAL = "PERSONAL"
    BUSINESS_APP = "BUSINESS_APP"
    BUSINESS_API = "BUSINESS_API"


@dataclass
class Numero:
    id: uuid.UUID
    cliente_id: uuid.UUID
    telefono: Telefono
    telefono_cifrado: bytes
    telefono_hash: str
    pais: str
    operadora: str | None
    tipo: TipoNumero

    @classmethod
    def nuevo(
        cls,
        cliente_id: uuid.UUID,
        telefono: Telefono,
        telefono_cifrado: bytes,
        telefono_hash: str,
        operadora: str | None,
        tipo: TipoNumero,
    ) -> "Numero":
        return cls(
            id=uuid.uuid4(),
            cliente_id=cliente_id,
            telefono=telefono,
            telefono_cifrado=telefono_cifrado,
            telefono_hash=telefono_hash,
            pais=telefono.pais,
            operadora=operadora,
            tipo=tipo,
        )