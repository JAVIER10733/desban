from __future__ import annotations

import uuid

import pytest

from desban.domain.entities.caso import Caso
from desban.domain.value_objects.estado import EstadoInvalidoError, EstadoNombre
from desban.domain.value_objects.motivo import Motivo
from desban.domain.value_objects.semaforo import Color, Semaforo


def _caso_nuevo() -> Caso:
    return Caso.nuevo(
        numero_id=uuid.uuid4(),
        motivo=Motivo.VOLUMEN,
    )


def test_reembolso_solo_si_perdido() -> None:
    c = _caso_nuevo()
    c.asignar_semaforo(Semaforo(Color.VERDE), 1500, 60)
    c.transitar(EstadoNombre.CLASIFICADO)
    assert c.calcular_reembolso_centavos() == 0
    c.transitar(EstadoNombre.APELADO)
    c.transitar(EstadoNombre.EN_ESPERA)
    c.transitar(EstadoNombre.PERDIDO)
    assert c.calcular_reembolso_centavos() == 900


def test_reembolso_rojo_cero() -> None:
    c = _caso_nuevo()
    c.asignar_semaforo(Semaforo(Color.ROJO), 2000, 0)
    c.transitar(EstadoNombre.CLASIFICADO)
    c.transitar(EstadoNombre.APELADO)
    c.transitar(EstadoNombre.PERDIDO)
    assert c.calcular_reembolso_centavos() == 0


def test_transiciones_se_registran() -> None:
    c = _caso_nuevo()
    c.transitar(EstadoNombre.CLASIFICADO)
    c.transitar(EstadoNombre.APELADO)
    assert len(c.transiciones_registradas) == 2


def test_transicion_invalida_lanza() -> None:
    c = _caso_nuevo()
    with pytest.raises(EstadoInvalidoError):
        c.transitar(EstadoNombre.GANADO)


def test_precio_negativo_rechazado() -> None:
    c = _caso_nuevo()
    with pytest.raises(ValueError):
        c.asignar_semaforo(Semaforo(Color.VERDE), -1, 60)


def test_reembolso_fuera_rango_rechazado() -> None:
    c = _caso_nuevo()
    with pytest.raises(ValueError):
        c.asignar_semaforo(Semaforo(Color.VERDE), 100, 101)