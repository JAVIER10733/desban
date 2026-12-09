from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status

from desban.application.dto.intake_in import IntakeIn
from desban.application.use_cases.intake import Intake
from desban.domain.ports.repos import (
    AuditoriaRepository,
    CasoRepository,
    ClienteRepository,
    NumeroRepository,
)
from desban.infrastructure.security.crypto import AESGCMCripto
from desban.interfaces.api.deps import (
    get_auditoria_repo,
    get_caso_repo,
    get_cliente_repo,
    get_cripto,
    get_numero_repo,
)
from desban.interfaces.api.schemas import IntakeRequest, IntakeResponse

router = APIRouter(prefix="/intake", tags=["intake"])


@router.post("", response_model=IntakeResponse)
async def intake(
    body: IntakeRequest,
    response: Response,
    casos: CasoRepository = Depends(get_caso_repo),
    clientes: ClienteRepository = Depends(get_cliente_repo),
    numeros: NumeroRepository = Depends(get_numero_repo),
    auditoria: AuditoriaRepository = Depends(get_auditoria_repo),
    cripto: AESGCMCripto = Depends(get_cripto),
) -> IntakeResponse:
    data = IntakeIn(**body.model_dump())
    uc = Intake(casos, clientes, numeros, auditoria, cripto)
    result = await uc.execute(data)
    response.status_code = (
        status.HTTP_201_CREATED if result.creado else status.HTTP_200_OK
    )
    return IntakeResponse(
        caso_id=result.caso.id,
        creado=result.creado,
        estado=result.caso.estado.nombre,
        semaforo=result.caso.semaforo.color if result.caso.semaforo else None,
    )