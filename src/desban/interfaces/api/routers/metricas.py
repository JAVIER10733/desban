from __future__ import annotations

from fastapi import APIRouter, Depends

from desban.application.use_cases.metricas import CalcularMetricas
from desban.domain.ports.repos import CasoRepository
from desban.interfaces.api.deps import get_caso_repo
from desban.interfaces.api.schemas import MetricasResponse

router = APIRouter(prefix="/metricas", tags=["metricas"])


@router.get("", response_model=MetricasResponse)
async def metricas(
    repo: CasoRepository = Depends(get_caso_repo),
) -> MetricasResponse:
    uc = CalcularMetricas(repo)
    out = await uc.execute()
    return MetricasResponse(**out.__dict__)