from __future__ import annotations

import pytest

from desban.domain.value_objects.estado import (
    Estado,
    EstadoInvalidoError,
    EstadoNombre,
)


def test_transicion_valida_nuevo_a_clasificado() -> None:
    e = Estado(EstadoNombre.NUEVO)
    nuevo = e.transitar_a(EstadoNombre.CLASIFICADO)
    assert nuevo.nombre == EstadoNombre.CLASIFICADO


def test_transicion_invalida_lanza_excepcion() -> None:
    e = Estado(EstadoNombre.NUEVO)
    with pytest.raises(EstadoInvalidoError):
        e.transitar_a(EstadoNombre.GANADO)


def test_terminal_no_permite_salir() -> None:
    e = Estado(EstadoNombre.GANADO)
    assert e.es_terminal
    with pytest.raises(EstadoInvalidoError):
        e.transitar_a(EstadoNombre.NUEVO)


def test_camino_completo() -> None:
    e = Estado(EstadoNombre.NUEVO)
    e = e.transitar_a(EstadoNombre.CLASIFICADO)
    e = e.transitar_a(EstadoNombre.APELADO)
    e = e.transitar_a(EstadoNombre.EN_ESPERA)
    e = e.transitar_a(EstadoNombre.REINTENTADO)
    e = e.transitar_a(EstadoNombre.GANADO)
    assert e.es_terminal


def test_reintentar_desde_nuevo_invalido() -> None:
    e = Estado(EstadoNombre.NUEVO)
    with pytest.raises(EstadoInvalidoError):
        e.transitar_a(EstadoNombre.REINTENTADO)