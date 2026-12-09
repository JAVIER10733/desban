from __future__ import annotations

import uuid
from typing import Any

import pytest

from desban.application.dto.intake_in import IntakeIn
from desban.application.use_cases.intake import Intake
from desban.domain.entities.caso import Caso
from desban.domain.entities.cliente import Cliente
from desban.domain.entities.numero import Numero
from desban.domain.ports.cripto import Cripto
from desban.domain.ports.repos import (
    AuditoriaRepository,
    CasoRepository,
    ClienteRepository,
    NumeroRepository,
)
from desban.domain.value_objects.motivo import Motivo
from desban.infrastructure.security.crypto import AESGCMCripto


class _MemCasoRepo(CasoRepository):
    def __init__(self) -> None:
        self._store: dict[uuid.UUID, Caso] = {}
        self._numeros: dict[uuid.UUID, uuid.UUID] = {}

    async def guardar(self, caso: Caso) -> None:
        self._store[caso.id] = caso
        self._numeros[caso.numero_id] = caso.id

    async def obtener(self, caso_id: uuid.UUID) -> Caso | None:
        return self._store.get(caso_id)

    async def buscar_por_numero(self, numero_id: uuid.UUID) -> list[Caso]:
        return [c for c in self._store.values() if c.numero_id == numero_id]

    async def casos_abiertos_por_hash(self, telefono_hash: str) -> list[Caso]:
        # En este test no tenemos acceso al hash aquí; usamos un truco:
        # guardamos el último hash seteado externamente.
        if telefono_hash != _MemCasoRepo._ultimo_hash:
            return []
        return [c for c in self._store.values() if c.estado.nombre.value not in
                ("GANADO", "PERDIDO", "MIGRACION")]

    async def listar(self, **_: Any) -> list[Caso]:
        return list(self._store.values())

    _ultimo_hash: str = ""


class _MemClienteRepo(ClienteRepository):
    def __init__(self) -> None:
        self._store: dict[uuid.UUID, Cliente] = {}

    async def guardar(self, cliente: Cliente) -> None:
        self._store[cliente.id] = cliente

    async def obtener(self, cliente_id: uuid.UUID) -> Cliente | None:
        return self._store.get(cliente_id)


class _MemNumeroRepo(NumeroRepository):
    def __init__(self) -> None:
        self._store: dict[uuid.UUID, Numero] = {}
        self._por_hash: dict[str, Numero] = {}

    async def guardar(self, numero: Numero) -> None:
        self._store[numero.id] = numero
        self._por_hash[numero.telefono_hash] = numero

    async def obtener(self, numero_id: uuid.UUID) -> Numero | None:
        return self._store.get(numero_id)

    async def buscar_por_hash(self, telefono_hash: str) -> Numero | None:
        return self._por_hash.get(telefono_hash)


class _MemAuditoria(AuditoriaRepository):
    def __init__(self) -> None:
        self.rows: list[dict[str, Any]] = []

    async def append(self, *, caso_id: uuid.UUID, autor: str, accion: str, payload: dict) -> None:
        self.rows.append(
            {"caso_id": caso_id, "autor": autor, "accion": accion, "payload": payload}
        )


@pytest.fixture
def cripto() -> AESGCMCripto:
    return AESGCMCripto("0" * 63 + "1", "test-salt")


@pytest.fixture
def repos(cripto: AESGCMCripto):
    casos = _MemCasoRepo()
    clientes = _MemClienteRepo()
    numeros = _MemNumeroRepo()
    auditoria = _MemAuditoria()

    # Parcheamos el repo de casos para que use el hash real del cripto
    original = casos.casos_abiertos_por_hash

    async def _patched(telefono_hash: str) -> list[Caso]:
        _MemCasoRepo._ultimo_hash = telefono_hash
        return await original(telefono_hash)

    casos.casos_abiertos_por_hash = _patched  # type: ignore[assignment]
    return casos, clientes, numeros, auditoria


@pytest.mark.asyncio
async def test_intake_crea_caso_nuevo(repos, cripto: Cripto) -> None:
    casos, clientes, numeros, auditoria = repos
    uc = Intake(casos, clientes, numeros, auditoria, cripto)
    data = IntakeIn(
        nombre_cliente="Ana",
        canal_contacto="email",
        telefono="+593991459589",
        motivo=Motivo.VOLUMEN,
    )
    r = await uc.execute(data)
    assert r.creado is True
    assert r.caso.estado.nombre.value == "NUEVO"
    assert len(auditoria.rows) == 1
    assert auditoria.rows[0]["accion"] == "INTAKE"


@pytest.mark.asyncio
async def test_intake_idempotente_por_hash(repos, cripto: Cripto) -> None:
    casos, clientes, numeros, auditoria = repos
    uc = Intake(casos, clientes, numeros, auditoria, cripto)
    data = IntakeIn(
        nombre_cliente="Ana",
        canal_contacto="email",
        telefono="+593991459589",
        motivo=Motivo.VOLUMEN,
    )
    r1 = await uc.execute(data)
    r2 = await uc.execute(data)
    assert r1.creado is True
    assert r2.creado is False
    assert r1.caso.id == r2.caso.id