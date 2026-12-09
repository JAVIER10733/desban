from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime

from desban.domain.entities.apelacion import Apelacion
from desban.domain.value_objects.estado import Estado, EstadoNombre
from desban.domain.value_objects.motivo import Motivo
from desban.domain.value_objects.semaforo import Semaforo


@dataclass
class Caso:
    id: uuid.UUID
    numero_id: uuid.UUID
    motivo: Motivo
    estado: Estado
    semaforo: Semaforo | None
    precio_centavos: int
    apelaciones_previas: int
    reembolso_pct: int
    plantilla_version: str | None
    historial_baneos: int
    baneo_definitivo: bool = False
    ya_negado: bool = False
    titularidad_documentada: bool = False
    reintento_usado: bool = False
    creado_en: datetime = field(default_factory=datetime.utcnow)
    actualizado_en: datetime = field(default_factory=datetime.utcnow)
    cerrado_en: datetime | None = None
    apelaciones: list[Apelacion] = field(default_factory=list)
    _transiciones: list[tuple[EstadoNombre, EstadoNombre, datetime]] = field(
        default_factory=list, repr=False
    )

    @classmethod
    def nuevo(
        cls,
        numero_id: uuid.UUID,
        motivo: Motivo,
        apelaciones_previas: int = 0,
        historial_baneos: int = 0,
        baneo_definitivo: bool = False,
        ya_negado: bool = False,
        titularidad_documentada: bool = False,
    ) -> "Caso":
        if apelaciones_previas < 0:
            raise ValueError("apelaciones_previas no puede ser negativo")
        if historial_baneos < 0:
            raise ValueError("historial_baneos no puede ser negativo")
        return cls(
            id=uuid.uuid4(),
            numero_id=numero_id,
            motivo=motivo,
            estado=Estado(EstadoNombre.NUEVO),
            semaforo=None,
            precio_centavos=0,
            apelaciones_previas=apelaciones_previas,
            reembolso_pct=0,
            plantilla_version=None,
            historial_baneos=historial_baneos,
            baneo_definitivo=baneo_definitivo,
            ya_negado=ya_negado,
            titularidad_documentada=titularidad_documentada,
        )

    def transitar(self, destino: EstadoNombre, ahora: datetime | None = None) -> None:
        origen = self.estado.nombre
        self.estado = self.estado.transitar_a(destino)
        ts = ahora or datetime.utcnow()
        self._transiciones.append((origen, destino, ts))
        self.actualizado_en = ts
        if destino == EstadoNombre.REINTENTADO:
            self.reintento_usado = True
        if self.estado.es_terminal and self.cerrado_en is None:
            self.cerrado_en = ts

    def asignar_semaforo(
        self,
        semaforo: Semaforo,
        precio_centavos: int,
        reembolso_pct: int,
    ) -> None:
        if precio_centavos < 0:
            raise ValueError("precio_centavos no puede ser negativo")
        if not 0 <= reembolso_pct <= 100:
            raise ValueError("reembolso_pct fuera de rango [0,100]")
        self.semaforo = semaforo
        self.precio_centavos = precio_centavos
        self.reembolso_pct = reembolso_pct

    def registrar_apelacion(self, apelacion: Apelacion) -> None:
        self.apelaciones.append(apelacion)

    def calcular_reembolso_centavos(self) -> int:
        if self.estado.nombre != EstadoNombre.PERDIDO:
            return 0
        return (self.precio_centavos * self.reembolso_pct) // 100

    @property
    def transiciones_registradas(
        self,
    ) -> list[tuple[EstadoNombre, EstadoNombre, datetime]]:
        return list(self._transiciones)