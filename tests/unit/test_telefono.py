from __future__ import annotations

import pytest

from desban.domain.value_objects.telefono import Telefono, TelefonoInvalidoError


@pytest.mark.parametrize(
    "valor,esperado",
    [
        ("+593991459589", "+593991459589"),
        ("+12025551234", "+12025551234"),
        ("+34612345678", "+34612345678"),
        ("593991459589", "+593991459589"),
        ("00593991459589", "+593991459589"),
        ("+52 55 1234 5678", "+525512345678"),
    ],
)
def test_telefonos_validos(valor: str, esperado: str) -> None:
    t = Telefono(valor)
    assert t.valor == esperado


@pytest.mark.parametrize(
    "valor",
    ["+0123456", "+123", "abc", "1234", "+01234567890"],
)
def test_telefonos_invalidos(valor: str) -> None:
    with pytest.raises(TelefonoInvalidoError):
        Telefono(valor)


def test_pais_ecuador() -> None:
    assert Telefono("+593991459589").pais == "EC"


def test_pais_desconocido() -> None:
    assert Telefono("+9991234567").pais == "XX"