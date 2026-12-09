from __future__ import annotations

import uuid
from typing import Protocol

from desban.domain.entities.caso import Caso
from desban.domain.entities.cliente import Cliente
from desban.domain.entities.numero import Numero


class CasoRepository(Protocol):
    async def guardar(self, caso: Caso) -> None: ...
    async def obtener(self, caso_id: uuid.UUID) -> Caso | None: ...
    async def buscar_por_numero(self, numero_id: uuid.UUID) -> list[Caso]: ...
    async def casos_abiertos_por_hash(self, telefono_hash: str) -> list[Caso]: ...
    async def listar(
        self,
        *,
        estado: str | None = None,
        semaforo: str | None = None,
        limite: int = 50,
        offset: int = 0,
    ) -> list[Caso]: ...


class ClienteRepository(Protocol):
    async def guardar(self, cliente: Cliente) -> None: ...
    async def obtener(self, cliente_id: uuid.UUID) -> Cliente | None: ...


class NumeroRepository(Protocol):
    async def guardar(self, numero: Numero) -> None: ...
    async def obtener(self, numero_id: uuid.UUID) -> Numero | None: ...
    async def buscar_por_hash(self, telefono_hash: str) -> Numero | None: ...


class AuditoriaRepository(Protocol):
    async def append(
        self,
        *,
        caso_id: uuid.UUID,
        autor: str,
        accion: str,
        payload: dict,
    ) -> None: ...