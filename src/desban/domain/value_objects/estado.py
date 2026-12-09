from __future__ import annotations

from enum import Enum


class EstadoNombre(str, Enum):
    NUEVO = "NUEVO"
    CLASIFICADO = "CLASIFICADO"
    APELADO = "APELADO"
    EN_ESPERA = "EN_ESPERA"
    REINTENTADO = "REINTENTADO"
    GANADO = "GANADO"
    PERDIDO = "PERDIDO"
    MIGRACION = "MIGRACION"


_TERMINALES = {EstadoNombre.GANADO, EstadoNombre.PERDIDO, EstadoNombre.MIGRACION}

_TRANSICIONES: dict[EstadoNombre, set[EstadoNombre]] = {
    EstadoNombre.NUEVO: {EstadoNombre.CLASIFICADO},
    EstadoNombre.CLASIFICADO: {EstadoNombre.APELADO},
    EstadoNombre.APELADO: {EstadoNombre.EN_ESPERA, EstadoNombre.PERDIDO},
    EstadoNombre.EN_ESPERA: {EstadoNombre.REINTENTADO, EstadoNombre.GANADO, EstadoNombre.PERDIDO},
    EstadoNombre.REINTENTADO: {EstadoNombre.GANADO, EstadoNombre.PERDIDO, EstadoNombre.MIGRACION},
}


class EstadoInvalidoError(Exception):
    """Transición de estado no permitida."""


class Estado:
    __slots__ = ("_nombre",)

    def __init__(self, nombre: EstadoNombre) -> None:
        if not isinstance(nombre, EstadoNombre):
            raise TypeError(f"nombre debe ser EstadoNombre, recibido {type(nombre).__name__}")
        self._nombre = nombre

    @property
    def nombre(self) -> EstadoNombre:
        return self._nombre

    @property
    def es_terminal(self) -> bool:
        return self._nombre in _TERMINALES

    def transitar_a(self, destino: EstadoNombre) -> "Estado":
        permitidas = _TRANSICIONES.get(self._nombre, set())
        if destino not in permitidas:
            raise EstadoInvalidoError(
                f"Transición inválida: {self._nombre.value} → {destino.value}"
            )
        return Estado(destino)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Estado):
            return self._nombre == other._nombre
        return False

    def __hash__(self) -> int:
        return hash(self._nombre)

    def __repr__(self) -> str:
        return f"Estado({self._nombre.value})"