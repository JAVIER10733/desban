from __future__ import annotations

from dataclasses import dataclass

from desban.domain.entities.caso import Caso
from desban.domain.value_objects.semaforo import Color, Semaforo


@dataclass(frozen=True)
class ResultadoClasificacion:
    color: Color
    es_definitivo: bool


class Clasificador:
    """Reglas literales del semáforo.

    VERDE: apelaciones_previas == 0 AND motivo identificable AND titularidad_documentada
    ROJO: apelaciones_previas >= 2 OR (baneo definitivo AND ya negado) OR historial_baneos >= 3
    AMARILLO: todo lo demás
    """

    def clasificar(
        self,
        *,
        apelaciones_previas: int,
        motivo_identificable: bool,
        titularidad_documentada: bool,
        baneo_definitivo: bool,
        ya_negado: bool,
        historial_baneos: int,
    ) -> ResultadoClasificacion:
        if apelaciones_previas < 0 or historial_baneos < 0:
            raise ValueError("contadores no pueden ser negativos")

        es_rojo = (
            apelaciones_previas >= 2
            or (baneo_definitivo and ya_negado)
            or historial_baneos >= 3
        )
        if es_rojo:
            return ResultadoClasificacion(Color.ROJO, es_definitivo=True)

        es_verde = (
            apelaciones_previas == 0
            and motivo_identificable
            and titularidad_documentada
        )
        if es_verde:
            return ResultadoClasificacion(Color.VERDE, es_definitivo=False)

        return ResultadoClasificacion(Color.AMARILLO, es_definitivo=False)

    def aplicar(self, caso: Caso, *, baneo_definitivo: bool, ya_negado: bool,
                titularidad_documentada: bool) -> ResultadoClasificacion:
        resultado = self.clasificar(
            apelaciones_previas=caso.apelaciones_previas,
            motivo_identificable=caso.motivo.identificable,
            titularidad_documentada=titularidad_documentada,
            baneo_definitivo=baneo_definitivo,
            ya_negado=ya_negado,
            historial_baneos=caso.historial_baneos,
        )
        return resultado

    @staticmethod
    def a_semaforo(color: Color) -> Semaforo:
        return Semaforo(color)