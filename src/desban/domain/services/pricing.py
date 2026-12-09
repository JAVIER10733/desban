from __future__ import annotations

from dataclasses import dataclass

from desban.domain.value_objects.semaforo import Color


@dataclass(frozen=True)
class Tarifa:
    precio_centavos: int
    reembolso_pct: int


class Pricing:
    def __init__(
        self,
        verde_centavos: int = 1500,
        amarillo_centavos: int = 800,
        rojo_centavos: int = 2000,
        reembolso_verde_pct: int = 60,
        reembolso_amarillo_pct: int = 70,
        reembolso_rojo_pct: int = 0,
    ) -> None:
        self._precios = {
            Color.VERDE: verde_centavos,
            Color.AMARILLO: amarillo_centavos,
            Color.ROJO: rojo_centavos,
        }
        self._reembolsos = {
            Color.VERDE: reembolso_verde_pct,
            Color.AMARILLO: reembolso_amarillo_pct,
            Color.ROJO: reembolso_rojo_pct,
        }

    def tarifa(self, color: Color) -> Tarifa:
        return Tarifa(
            precio_centavos=self._precios[color],
            reembolso_pct=self._reembolsos[color],
        )