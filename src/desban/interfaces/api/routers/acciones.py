from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status

from desban.application.use_cases.cerrar import (
    CasoYaCerradoError,
    CerrarCaso,
    ResultadoCierre,
)
from desban.application.use_cases.clasificar import CasoNoEncontradoError
from desban.application.use_cases.ejecutar import EjecutarApelacion
from desban.application.use_cases.seguimiento import (
    ReintentoNoPermitidoError,
    Seguimiento,
)
from desban.domain.entities.apelacion import CanalApelacion
from desban.domain.ports.repos import AuditoriaRepository, CasoRepository
from desban.interfaces.api.deps import get_auditoria_repo, get_caso_repo
from desban.interfaces.api.schemas import ApelacionRequest, CierreRequest, CierreResponse

router = APIRouter(prefix="/casos", tags=["acciones"])


@router.post("/{caso_id}/apelar", status_code=status.HTTP_201_CREATED)
async def apelar(
    caso_id: uuid.UUID,
    body: ApelacionRequest,
    request: Request,
    repo: CasoRepository = Depends(get_caso_repo),
    auditoria: AuditoriaRepository = Depends(get_auditoria_repo),
) -> dict:
    renderer = request.app.state.renderer
    uc = EjecutarApelacion(repo, auditoria, renderer)
    try:
        canal = CanalApelacion(body.canal)
        apelacion = await uc.execute(caso_id, canal, body.contexto)
    except CasoNoEncontradoError as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    except ValueError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e
    return {
        "apelacion_id": str(apelacion.id),
        "plantilla_version": apelacion.plantilla_version,
        "longitud": len(apelacion.texto),
    }


@router.post("/{caso_id}/reintentar", status_code=status.HTTP_200_OK)
async def reintentar(
    caso_id: uuid.UUID,
    repo: CasoRepository = Depends(get_caso_repo),
    auditoria: AuditoriaRepository = Depends(get_auditoria_repo),
) -> dict:
    uc = Seguimiento(repo, auditoria)
    try:
        await uc.reintentar(caso_id)
    except CasoNoEncontradoError as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    except ReintentoNoPermitidoError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e
    return {"caso_id": str(caso_id), "estado": "REINTENTADO"}


@router.post("/{caso_id}/cerrar", response_model=CierreResponse)
async def cerrar(
    caso_id: uuid.UUID,
    body: CierreRequest,
    repo: CasoRepository = Depends(get_caso_repo),
    auditoria: AuditoriaRepository = Depends(get_auditoria_repo),
) -> CierreResponse:
    uc = CerrarCaso(repo, auditoria)
    try:
        resultado = ResultadoCierre(body.resultado)
        out = await uc.execute(caso_id, resultado)
    except CasoNoEncontradoError as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    except CasoYaCerradoError as e:
        raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e
    return CierreResponse(**out)