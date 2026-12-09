from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status

from desban.application.use_cases.clasificar import (
    CasoNoEncontradoError,
    ClasificarCaso,
)
from desban.application.use_cases.intake import caso_a_out
from desban.domain.ports.repos import AuditoriaRepository, CasoRepository
from desban.domain.services.clasificador import Clasificador
from desban.domain.services.pricing import Pricing
from desban.interfaces.api.deps import (
    get_auditoria_repo,
    get_caso_repo,
    get_clasificador,
    get_pricing,
)
from desban.interfaces.api.schemas import CasoResponse

router = APIRouter(prefix="/casos", tags=["casos"])


@router.get("", response_model=list[CasoResponse])
async def listar(
    estado: str | None = Query(default=None),
    semaforo: str | None = Query(default=None),
    limite: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    repo: CasoRepository = Depends(get_caso_repo),
) -> list[CasoResponse]:
    casos = await repo.listar(estado=estado, semaforo=semaforo, limite=limite, offset=offset)
    return [caso_a_out(c).model_dump() for c in casos]  # type: ignore[return-value]


@router.get("/{caso_id}", response_model=CasoResponse)
async def obtener(
    caso_id: uuid.UUID,
    repo: CasoRepository = Depends(get_caso_repo),
) -> CasoResponse:
    caso = await repo.obtener(caso_id)
    if caso is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "caso no encontrado")
    return caso_a_out(caso)


@router.post("/{caso_id}/clasificar", response_model=CasoResponse, status_code=status.HTTP_200_OK)
async def clasificar(
    caso_id: uuid.UUID,
    repo: CasoRepository = Depends(get_caso_repo),
    auditoria: AuditoriaRepository = Depends(get_auditoria_repo),
    clasificador: Clasificador = Depends(get_clasificador),
    pricing: Pricing = Depends(get_pricing),
) -> CasoResponse:
    uc = ClasificarCaso(repo, auditoria, clasificador, pricing)
    try:
        caso = await uc.execute(caso_id)
    except CasoNoEncontradoError as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e)) from e
    return caso_a_out(caso)