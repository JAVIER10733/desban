from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from desban.domain.entities.apelacion import (
    Apelacion,
    CanalApelacion,
    ResultadoApelacion,
)
from desban.domain.entities.caso import Caso
from desban.domain.ports.repos import CasoRepository
from desban.domain.value_objects.estado import Estado, EstadoNombre
from desban.domain.value_objects.motivo import Motivo
from desban.domain.value_objects.semaforo import Color, Semaforo
from desban.infrastructure.db.models import ApelacionModel, CasoModel


def _to_dt(v: datetime | None) -> datetime:
    if v is None:
        return datetime.now(timezone.utc).replace(tzinfo=None)
    if v.tzinfo is not None:
        return v.replace(tzinfo=None)
    return v


def _domain(model: CasoModel) -> Caso:
    caso = Caso(
        id=model.id,
        numero_id=model.numero_id,
        motivo=Motivo(model.motivo),
        estado=Estado(EstadoNombre(model.estado)),
        semaforo=Semaforo(Color(model.semaforo)) if model.semaforo else None,
        precio_centavos=model.precio_centavos,
        apelaciones_previas=model.apelaciones_previas,
        reembolso_pct=model.reembolso_pct,
        plantilla_version=model.plantilla_version,
        historial_baneos=model.historial_baneos,
        baneo_definitivo=model.baneo_definitivo,
        ya_negado=model.ya_negado,
        titularidad_documentada=model.titularidad_documentada,
        reintento_usado=model.reintento_usado,
        creado_en=_to_dt(model.creado_en),
        actualizado_en=_to_dt(model.actualizado_en),
        cerrado_en=_to_dt(model.cerrado_en) if model.cerrado_en else None,
    )
    for am in model.apelaciones:
        caso.apelaciones.append(
            Apelacion(
                id=am.id,
                caso_id=am.caso_id,
                canal=CanalApelacion(am.canal),
                texto=am.texto,
                plantilla_version=am.plantilla_version,
                enviada_en=_to_dt(am.enviada_en),
                resultado=ResultadoApelacion(am.resultado),
            )
        )
    return caso


class SqlaCasoRepository(CasoRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def guardar(self, caso: Caso) -> None:
        stmt = select(CasoModel).where(CasoModel.id == caso.id)
        result = await self._s.execute(stmt)
        model = result.scalar_one_or_none()
        if model is None:
            model = CasoModel(
                id=caso.id,
                numero_id=caso.numero_id,
                motivo=caso.motivo.value,
                estado=caso.estado.nombre.value,
                semaforo=caso.semaforo.color.value if caso.semaforo else None,
                precio_centavos=caso.precio_centavos,
                apelaciones_previas=caso.apelaciones_previas,
                reembolso_pct=caso.reembolso_pct,
                plantilla_version=caso.plantilla_version,
                historial_baneos=caso.historial_baneos,
                baneo_definitivo=caso.baneo_definitivo,
                ya_negado=caso.ya_negado,
                titularidad_documentada=caso.titularidad_documentada,
                reintento_usado=caso.reintento_usado,
                creado_en=caso.creado_en,
                actualizado_en=caso.actualizado_en,
                cerrado_en=caso.cerrado_en,
            )
            self._s.add(model)
        else:
            model.estado = caso.estado.nombre.value
            model.semaforo = caso.semaforo.color.value if caso.semaforo else None
            model.precio_centavos = caso.precio_centavos
            model.reembolso_pct = caso.reembolso_pct
            model.plantilla_version = caso.plantilla_version
            model.reintento_usado = caso.reintento_usado
            model.actualizado_en = caso.actualizado_en
            model.cerrado_en = caso.cerrado_en

        await self._s.flush()

        existentes = {a.id for a in (model.apelaciones or [])}
        for ap in caso.apelaciones:
            if ap.id not in existentes:
                self._s.add(
                    ApelacionModel(
                        id=ap.id,
                        caso_id=caso.id,
                        canal=ap.canal.value,
                        texto=ap.texto,
                        plantilla_version=ap.plantilla_version,
                        enviada_en=ap.enviada_en,
                        resultado=ap.resultado.value,
                    )
                )
        await self._s.flush()

    async def obtener(self, caso_id: uuid.UUID) -> Caso | None:
        stmt = select(CasoModel).where(CasoModel.id == caso_id)
        result = await self._s.execute(stmt)
        model = result.scalar_one_or_none()
        return _domain(model) if model else None

    async def buscar_por_numero(self, numero_id: uuid.UUID) -> list[Caso]:
        stmt = select(CasoModel).where(CasoModel.numero_id == numero_id)
        result = await self._s.execute(stmt)
        return [_domain(m) for m in result.scalars().all()]

    async def casos_abiertos_por_hash(self, telefono_hash: str) -> list[Caso]:
        from desban.infrastructure.db.models import NumeroModel

        stmt = (
            select(CasoModel)
            .join(NumeroModel, NumeroModel.id == CasoModel.numero_id)
            .where(NumeroModel.telefono_hash == telefono_hash)
            .where(
                CasoModel.estado.notin_(
                    ["GANADO", "PERDIDO", "MIGRACION"]
                )
            )
        )
        result = await self._s.execute(stmt)
        return [_domain(m) for m in result.scalars().all()]

    async def listar(
        self,
        *,
        estado: str | None = None,
        semaforo: str | None = None,
        limite: int = 50,
        offset: int = 0,
    ) -> list[Caso]:
        stmt = select(CasoModel)
        if estado:
            stmt = stmt.where(CasoModel.estado == estado)
        if semaforo:
            stmt = stmt.where(CasoModel.semaforo == semaforo)
        stmt = stmt.order_by(CasoModel.actualizado_en.desc()).offset(offset).limit(limite)
        result = await self._s.execute(stmt)
        return [_domain(m) for m in result.scalars().all()]