from __future__ import annotations

import asyncio

from desban.config import get_settings
from desban.domain.entities.caso import Caso
from desban.domain.entities.cliente import Cliente
from desban.domain.entities.numero import Numero, TipoNumero
from desban.domain.value_objects.estado import EstadoNombre
from desban.domain.value_objects.motivo import Motivo
from desban.domain.value_objects.telefono import Telefono
from desban.infrastructure.db.models import Base, CasoModel, ClienteModel, NumeroModel
from desban.infrastructure.db.session import build_engine, build_session_factory
from desban.infrastructure.security.crypto import AESGCMCripto


EJEMPLOS = [
    {
        "tel": "+593991000001",
        "motivo": Motivo.VOLUMEN,
        "apelaciones": 0,
        "historial": 0,
        "estado": EstadoNombre.NUEVO,
    },
    {
        "tel": "+593991000002",
        "motivo": Motivo.APP_MODIFICADA,
        "apelaciones": 1,
        "historial": 1,
        "estado": EstadoNombre.CLASIFICADO,
    },
    {
        "tel": "+593991000003",
        "motivo": Motivo.SPAM_DENUNCIADO,
        "apelaciones": 3,
        "historial": 4,
        "estado": EstadoNombre.NUEVO,
    },
]


async def main() -> None:
    settings = get_settings()
    engine = build_engine(settings)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = build_session_factory(engine)
    cripto = AESGCMCripto(settings.crypto_key_hex, settings.crypto_salt)

    async with factory() as session:
        for ex in EJEMPLOS:
            cliente = Cliente.nuevo(nombre=f"Cliente {ex['tel'][-4:]}", canal_contacto="email")
            session.add(
                ClienteModel(
                    id=cliente.id,
                    nombre=cliente.nombre,
                    canal_contacto=cliente.canal_contacto,
                    creado_en=cliente.creado_en,
                )
            )
            tel = Telefono(ex["tel"])
            numero = Numero.nuevo(
                cliente_id=cliente.id,
                telefono=tel,
                telefono_cifrado=cripto.cifrar(tel.valor),
                telefono_hash=cripto.hash_busqueda(tel.valor),
                operadora="Claro",
                tipo=TipoNumero.PERSONAL,
            )
            session.add(
                NumeroModel(
                    id=numero.id,
                    cliente_id=numero.cliente_id,
                    telefono_cifrado=numero.telefono_cifrado,
                    telefono_hash=numero.telefono_hash,
                    pais=numero.pais,
                    operadora=numero.operadora,
                    tipo=numero.tipo.value,
                )
            )
            caso = Caso.nuevo(
                numero_id=numero.id,
                motivo=ex["motivo"],
                apelaciones_previas=ex["apelaciones"],
                historial_baneos=ex["historial"],
            )
            if ex["estado"] != EstadoNombre.NUEVO:
                caso.transitar(ex["estado"])
            session.add(
                CasoModel(
                    id=caso.id,
                    numero_id=caso.numero_id,
                    motivo=caso.motivo.value,
                    estado=caso.estado.nombre.value,
                    semaforo=None,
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
            )
        await session.commit()
    await engine.dispose()
    print("seed: 3 casos cargados (VERDE, AMARILLO, ROJO)")


if __name__ == "__main__":
    asyncio.run(main())