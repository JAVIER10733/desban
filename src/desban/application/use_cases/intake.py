from __future__ import annotations

from desban.application.dto.caso_out import CasoOut
from desban.application.dto.intake_in import IntakeIn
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
from desban.domain.value_objects.telefono import Telefono


class IntakeResult:
    __slots__ = ("caso", "creado")

    def __init__(self, caso: Caso, creado: bool) -> None:
        self.caso = caso
        self.creado = creado


class Intake:
    def __init__(
        self,
        casos: CasoRepository,
        clientes: ClienteRepository,
        numeros: NumeroRepository,
        auditoria: AuditoriaRepository,
        cripto: Cripto,
    ) -> None:
        self._casos = casos
        self._clientes = clientes
        self._numeros = numeros
        self._auditoria = auditoria
        self._cripto = cripto

    async def execute(self, data: IntakeIn) -> IntakeResult:
        telefono = Telefono(data.telefono)
        cifrado = self._cripto.cifrar(telefono.valor)
        hash_busq = self._cripto.hash_busqueda(telefono.valor)

        abiertos = await self._casos.casos_abiertos_por_hash(hash_busq)
        if abiertos:
            return IntakeResult(caso=abiertos[0], creado=False)

        numero_existente = await self._numeros.buscar_por_hash(hash_busq)
        if numero_existente is not None:
            numero = numero_existente
        else:
            cliente = Cliente.nuevo(
                nombre=data.nombre_cliente,
                canal_contacto=data.canal_contacto,
            )
            await self._clientes.guardar(cliente)
            numero = Numero.nuevo(
                cliente_id=cliente.id,
                telefono=telefono,
                telefono_cifrado=cifrado,
                telefono_hash=hash_busq,
                operadora=data.operadora,
                tipo=data.tipo_numero,
            )
            await self._numeros.guardar(numero)

        caso = Caso.nuevo(
            numero_id=numero.id,
            motivo=data.motivo,
            apelaciones_previas=data.apelaciones_previas,
            historial_baneos=data.historial_baneos,
            baneo_definitivo=data.baneo_definitivo,
            ya_negado=data.ya_negado,
            titularidad_documentada=data.titularidad_documentada,
        )
        await self._casos.guardar(caso)
        await self._auditoria.append(
            caso_id=caso.id,
            autor="sistema",
            accion="INTAKE",
            payload={
                "numero_id": str(numero.id),
                "motivo": data.motivo.value,
                "apelaciones_previas": data.apelaciones_previas,
                "historial_baneos": data.historial_baneos,
            },
        )
        return IntakeResult(caso=caso, creado=True)


def caso_a_out(caso: Caso) -> CasoOut:
    return CasoOut(
        id=caso.id,
        numero_id=caso.numero_id,
        motivo=caso.motivo,
        estado=caso.estado.nombre,
        semaforo=caso.semaforo.color if caso.semaforo else None,
        precio_centavos=caso.precio_centavos,
        apelaciones_previas=caso.apelaciones_previas,
        reembolso_pct=caso.reembolso_pct,
        plantilla_version=caso.plantilla_version,
        historial_baneos=caso.historial_baneos,
        creado_en=caso.creado_en,
        actualizado_en=caso.actualizado_en,
        cerrado_en=caso.cerrado_en,
        reembolso_aplicable_centavos=caso.calcular_reembolso_centavos(),
    )