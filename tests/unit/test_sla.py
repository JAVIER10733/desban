from __future__ import annotations

import uuid
from datetime import datetime, timedelta

from desban.domain.entities.caso import Caso
from desban.domain.services.sla import SLA
from desban.domain.value_objects.estado import Estado, EstadoNombre
from desban.domain.value_objects.motivo import Motivo


def _caso(estado: EstadoNombre, hace: timedelta) -> Caso:
    c = Caso(
        id=uuid.uuid4(),
        numero_id=uuid.uuid4(),
        motivo=Motivo.VOLUMEN,
        estado=Estado(estado),
        semaforo=None,
        precio_centavos=0,
        apelaciones_previas=0,
        reembolso_pct=0,
        plantilla_version=None,
        historial_baneos=0,
    )
    c.actualizado_en = datetime.utcnow() - hace
    return c


def test_alerta_24h_clasificado() -> None:
    sla = SLA()
    caso = _caso(EstadoNombre.CLASIFICADO, timedelta(hours=25))
    d = sla.evaluar(caso, datetime.utcnow())
    assert d.requiere_alerta is True


def test_sin_alerta_antes_de_24h() -> None:
    sla = SLA()
    caso = _caso(EstadoNombre.CLASIFICADO, timedelta(hours=12))
    d = sla.evaluar(caso, datetime.utcnow())
    assert d.requiere_alerta is False


def test_reintento_permite_tras_72h_en_espera() -> None:
    sla = SLA()
    caso = _caso(EstadoNombre.EN_ESPERA, timedelta(hours=73))
    d = sla.evaluar(caso, datetime.utcnow())
    assert d.permite_reintento is True


def test_cierre_automatico_tras_7d() -> None:
    sla = SLA()
    caso = _caso(EstadoNombre.EN_ESPERA, timedelta(days=8))
    d = sla.evaluar(caso, datetime.utcnow())
    assert d.requiere_cierre_automatico is True