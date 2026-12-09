from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


def _uuid_pk() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


class ClienteModel(Base):
    __tablename__ = "clientes"

    id: Mapped[uuid.UUID] = _uuid_pk()
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    canal_contacto: Mapped[str] = mapped_column(String(60), nullable=False)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )

    numeros = relationship("NumeroModel", back_populates="cliente", lazy="selectin")


class NumeroModel(Base):
    __tablename__ = "numeros"

    id: Mapped[uuid.UUID] = _uuid_pk()
    cliente_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("clientes.id"), nullable=False
    )
    telefono_cifrado: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    telefono_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    pais: Mapped[str] = mapped_column(String(2), nullable=False)
    operadora: Mapped[str | None] = mapped_column(String(60), nullable=True)
    tipo: Mapped[str] = mapped_column(
        SAEnum("PERSONAL", "BUSINESS_APP", "BUSINESS_API", name="tipo_numero"),
        nullable=False,
    )

    cliente = relationship("ClienteModel", back_populates="numeros", lazy="selectin")
    casos = relationship("CasoModel", back_populates="numero", lazy="selectin")


class CasoModel(Base):
    __tablename__ = "casos"
    __table_args__ = (
        Index("ix_casos_estado", "estado"),
        Index("ix_casos_semaforo", "semaforo"),
        Index("ix_casos_actualizado", "actualizado_en"),
    )

    id: Mapped[uuid.UUID] = _uuid_pk()
    numero_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("numeros.id"), nullable=False
    )
    motivo: Mapped[str] = mapped_column(
        SAEnum(
            "VOLUMEN",
            "APP_MODIFICADA",
            "NUMERO_RECICLADO",
            "EQUIPO_NUEVO",
            "BUSINESS_API",
            "SPAM_DENUNCIADO",
            "DESCONOCIDO",
            name="motivo_caso",
        ),
        nullable=False,
    )
    estado: Mapped[str] = mapped_column(
        SAEnum(
            "NUEVO",
            "CLASIFICADO",
            "APELADO",
            "EN_ESPERA",
            "REINTENTADO",
            "GANADO",
            "PERDIDO",
            "MIGRACION",
            name="estado_caso",
        ),
        nullable=False,
    )
    semaforo: Mapped[str | None] = mapped_column(
        SAEnum("VERDE", "AMARILLO", "ROJO", name="semaforo_color", native_enum=False),
        nullable=True,
    )
    precio_centavos: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    apelaciones_previas: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    reembolso_pct: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    plantilla_version: Mapped[str | None] = mapped_column(String(40), nullable=True)
    historial_baneos: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    baneo_definitivo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    ya_negado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    titularidad_documentada: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    reintento_usado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    cerrado_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    numero = relationship("NumeroModel", back_populates="casos", lazy="selectin")
    apelaciones = relationship(
        "ApelacionModel", back_populates="caso", lazy="selectin", cascade="all, delete-orphan"
    )


class ApelacionModel(Base):
    __tablename__ = "apelaciones"

    id: Mapped[uuid.UUID] = _uuid_pk()
    caso_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("casos.id"), nullable=False
    )
    canal: Mapped[str] = mapped_column(
        SAEnum("APP", "EMAIL", "BSP", name="canal_apelacion"), nullable=False
    )
    texto: Mapped[str] = mapped_column(Text, nullable=False)
    plantilla_version: Mapped[str] = mapped_column(String(40), nullable=False)
    enviada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    resultado: Mapped[str] = mapped_column(
        SAEnum("PENDIENTE", "ACEPTADA", "NEGADA", name="resultado_apelacion"),
        nullable=False,
        default="PENDIENTE",
    )

    caso = relationship("CasoModel", back_populates="apelaciones")


class AuditoriaModel(Base):
    __tablename__ = "auditoria"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    caso_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False, index=True)
    autor: Mapped[str] = mapped_column(String(60), nullable=False)
    accion: Mapped[str] = mapped_column(String(40), nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )