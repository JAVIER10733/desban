from __future__ import annotations

from enum import Enum


class Color(str, Enum):
    VERDE = "VERDE"
    AMARILLO = "AMARILLO"
    ROJO = "ROJO"


class Semaforo:
    __slots__ = ("_color",)

    def __init__(self, color: Color) -> None:
        if not isinstance(color, Color):
            raise TypeError(f"color debe ser Color, recibido {type(color).__name__}")
        self._color = color

    @property
    def color(self) -> Color:
        return self._color

    @classmethod
    def verde(cls) -> "Semaforo":
        return cls(Color.VERDE)

    @classmethod
    def amarillo(cls) -> "Semaforo":
        return cls(Color.AMARILLO)

    @classmethod
    def rojo(cls) -> "Semaforo":
        return cls(Color.ROJO)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Semaforo):
            return self._color == other._color
        return False

    def __hash__(self) -> int:
        return hash(self._color)

    def __repr__(self) -> str:
        return f"Semaforo({self._color.value})"