from __future__ import annotations

from dataclasses import dataclass, field

from desban.domain.entities.caso import Caso
from desban.domain.ports.repos import CasoRepository
from desban.domain.value_objects.estado import EstadoNombre
from desban.domain.value_objects.semaforo import Color


@dataclass
class MetricasOut:
    total_casos: int = 0
    por_color: dict[str, int] = field(default_factory=dict)
    tiempo_medio_horas: float = 0.0
    tasa_exito_global: float = 0.0
    tasa_exito_por_color: dict[str, float] = field(default_factory=dict)
    reembolso_total_centavos: int = 0
    reembolso_pct_promedio: float = 0.0


class CalcularMetricas:
    def __init__(self, casos: CasoRepository) -> None:
        self._casos = casos

    async def execute(self) -> MetricasOut:
        todos: list[Caso] = []
        for color in (Color.VERDE, Color.AMARILLO, Color.ROJO):
            todos.extend(await self._casos.listar(semaforo=color.value))

        out = MetricasOut(total_casos=len(todos))
        deltas: list[float] = []
        exitos = 0
        totales_cerrados = 0
        for c in todos:
            color = c.semaforo.color.value if c.semaforo else "SIN_COLOR"
            out.por_color[color] = out.por_color.get(color, 0) + 1
            if c.estado.es_terminal:
                totales_cerrados += 1
                if c.estado.nombre == EstadoNombre.GANADO:
                    exitos += 1
                out.reembolso_total_centavos += c.calcular_reembolso_centavos()
                delta = (c.cerrado_en - c.creado_en).total_seconds() / 3600.0  # type: ignore[operator]
                deltas.append(delta)
                k = color
                out.tasa_exito_por_color[k] = out.tasa_exito_por_color.get(k, 0.0)

        # tasa por color
        por_color_exit: dict[str, int] = {}
        por_color_tot: dict[str, int] = {}
        for c in todos:
            if not c.estado.es_terminal or c.semaforo is None:
                continue
            k = c.semaforo.color.value
            por_color_tot[k] = por_color_tot.get(k, 0) + 1
            if c.estado.nombre == EstadoNombre.GANADO:
                por_color_exit[k] = por_color_exit.get(k, 0) + 1
        for k, total in por_color_tot.items():
            out.tasa_exito_por_color[k] = (
                por_color_exit.get(k, 0) / total if total else 0.0
            )

        out.tiempo_medio_horas = (
            sum(deltas) / len(deltas) if deltas else 0.0
        )
        out.tasa_exito_global = (
            exitos / totales_cerrados if totales_cerrados else 0.0
        )
        reembolsables = [c for c in todos if c.estado.nombre == EstadoNombre.PERDIDO]
        out.reembolso_pct_promedio = (
            sum(c.reembolso_pct for c in reembolsables) / len(reembolsables)
            if reembolsables
            else 0.0
        )
        return out