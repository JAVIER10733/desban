from __future__ import annotations

import pytest

from desban.domain.services.clasificador import Clasificador
from desban.domain.value_objects.semaforo import Color


def test_verde_puro(clasificador: Clasificador) -> None:
    r = clasificador.clasificar(
        apelaciones_previas=0,
        motivo_identificable=True,
        titularidad_documentada=True,
        baneo_definitivo=False,
        ya_negado=False,
        historial_baneos=0,
    )
    assert r.color == Color.VERDE


def test_amarillo_sin_titularidad(clasificador: Clasificador) -> None:
    r = clasificador.clasificar(
        apelaciones_previas=0,
        motivo_identificable=True,
        titularidad_documentada=False,
        baneo_definitivo=False,
        ya_negado=False,
        historial_baneos=0,
    )
    assert r.color == Color.AMARILLO


def test_amarillo_motivo_no_identificable(clasificador: Clasificador) -> None:
    r = clasificador.clasificar(
        apelaciones_previas=0,
        motivo_identificable=False,
        titularidad_documentada=True,
        baneo_definitivo=False,
        ya_negado=False,
        historial_baneos=0,
    )
    assert r.color == Color.AMARILLO


def test_rojo_por_apelaciones_previas(clasificador: Clasificador) -> None:
    r = clasificador.clasificar(
        apelaciones_previas=2,
        motivo_identificable=True,
        titularidad_documentada=True,
        baneo_definitivo=False,
        ya_negado=False,
        historial_baneos=0,
    )
    assert r.color == Color.ROJO


def test_rojo_por_definitivo_y_negado(clasificador: Clasificador) -> None:
    r = clasificador.clasificar(
        apelaciones_previas=0,
        motivo_identificable=True,
        titularidad_documentada=True,
        baneo_definitivo=True,
        ya_negado=True,
        historial_baneos=0,
    )
    assert r.color == Color.ROJO


def test_rojo_por_historial(clasificador: Clasificador) -> None:
    r = clasificador.clasificar(
        apelaciones_previas=0,
        motivo_identificable=True,
        titularidad_documentada=True,
        baneo_definitivo=False,
        ya_negado=False,
        historial_baneos=3,
    )
    assert r.color == Color.ROJO


def test_borde_apelaciones_uno_no_es_rojo(clasificador: Clasificador) -> None:
    r = clasificador.clasificar(
        apelaciones_previas=1,
        motivo_identificable=True,
        titularidad_documentada=True,
        baneo_definitivo=False,
        ya_negado=False,
        historial_baneos=0,
    )
    assert r.color == Color.AMARILLO


def test_borde_historial_dos_no_es_rojo(clasificador: Clasificador) -> None:
    r = clasificador.clasificar(
        apelaciones_previas=0,
        motivo_identificable=True,
        titularidad_documentada=True,
        baneo_definitivo=False,
        ya_negado=False,
        historial_baneos=2,
    )
    assert r.color == Color.AMARILLO


def test_definitivo_sin_ya_negado_no_es_rojo(clasificador: Clasificador) -> None:
    r = clasificador.clasificar(
        apelaciones_previas=0,
        motivo_identificable=True,
        titularidad_documentada=True,
        baneo_definitivo=True,
        ya_negado=False,
        historial_baneos=0,
    )
    assert r.color == Color.VERDE


def test_negativos_rechazados(clasificador: Clasificador) -> None:
    with pytest.raises(ValueError):
        clasificador.clasificar(
            apelaciones_previas=-1,
            motivo_identificable=True,
            titularidad_documentada=True,
            baneo_definitivo=False,
            ya_negado=False,
            historial_baneos=0,
        )