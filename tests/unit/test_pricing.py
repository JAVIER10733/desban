from __future__ import annotations

from desban.domain.services.pricing import Pricing
from desban.domain.value_objects.semaforo import Color


def test_precios_por_defecto() -> None:
    p = Pricing()
    assert p.tarifa(Color.VERDE).precio_centavos == 1500
    assert p.tarifa(Color.AMARILLO).precio_centavos == 800
    assert p.tarifa(Color.ROJO).precio_centavos == 2000


def test_reembolsos_por_defecto() -> None:
    p = Pricing()
    assert p.tarifa(Color.VERDE).reembolso_pct == 60
    assert p.tarifa(Color.AMARILLO).reembolso_pct == 70
    assert p.tarifa(Color.ROJO).reembolso_pct == 0