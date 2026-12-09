from __future__ import annotations

from enum import Enum


class Motivo(str, Enum):
    VOLUMEN = "VOLUMEN"
    APP_MODIFICADA = "APP_MODIFICADA"
    NUMERO_RECICLADO = "NUMERO_RECICLADO"
    EQUIPO_NUEVO = "EQUIPO_NUEVO"
    BUSINESS_API = "BUSINESS_API"
    SPAM_DENUNCIADO = "SPAM_DENUNCIADO"
    DESCONOCIDO = "DESCONOCIDO"

    @property
    def identificable(self) -> bool:
        return self != Motivo.DESCONOCIDO

    @property
    def plantilla(self) -> str:
        return {
            Motivo.VOLUMEN: "volumen",
            Motivo.APP_MODIFICADA: "app_modificada",
            Motivo.NUMERO_RECICLADO: "numero_reciclado",
            Motivo.EQUIPO_NUEVO: "equipo_nuevo",
            Motivo.BUSINESS_API: "business_api",
            Motivo.SPAM_DENUNCIADO: "volumen",
            Motivo.DESCONOCIDO: "volumen",
        }[self]