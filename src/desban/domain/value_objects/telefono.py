from __future__ import annotations

import re

_E164_RE = re.compile(r"^\+[1-9]\d{6,14}$")


class TelefonoInvalidoError(ValueError):
    """Teléfono no cumple E.164."""


class Telefono:
    __slots__ = ("_valor",)

    def __init__(self, valor: str) -> None:
        normalizado = self._normalizar(valor)
        if not _E164_RE.match(normalizado):
            raise TelefonoInvalidoError(f"Teléfono inválido E.164: {valor!r}")
        self._valor = normalizado

    @staticmethod
    def _normalizar(valor: str) -> str:
        limpio = re.sub(r"\s+", "", valor or "")
        if limpio.startswith("+"):
            return limpio
        if limpio.startswith("00"):
            return "+" + limpio[2:]
        return "+" + limpio

    @property
    def valor(self) -> str:
        return self._valor

    @property
    def pais(self) -> str:
        digitos = self._valor[1:]
        if digitos.startswith("1"):
            return "US"
        if digitos.startswith("593"):
            return "EC"
        if digitos.startswith("52"):
            return "MX"
        if digitos.startswith("34"):
            return "ES"
        if digitos.startswith("54"):
            return "AR"
        if digitos.startswith("55"):
            return "BR"
        if digitos.startswith("57"):
            return "CO"
        if digitos.startswith("56"):
            return "CL"
        if digitos.startswith("51"):
            return "PE"
        if digitos.startswith("58"):
            return "VE"
        return "XX"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Telefono):
            return self._valor == other._valor
        return False

    def __hash__(self) -> int:
        return hash(self._valor)

    def __repr__(self) -> str:
        return f"Telefono({self._valor})"