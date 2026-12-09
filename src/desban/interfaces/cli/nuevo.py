from __future__ import annotations

import asyncio

import typer

from desban.application.dto.intake_in import IntakeIn
from desban.application.use_cases.intake import Intake
from desban.config import get_settings
from desban.domain.value_objects.motivo import Motivo
from desban.infrastructure.db.repositories.auditoria import SqlaAuditoriaRepository
from desban.infrastructure.db.repositories.casos import SqlaCasoRepository
from desban.infrastructure.db.repositories.clientes import SqlaClienteRepository
from desban.infrastructure.db.repositories.numeros import SqlaNumeroRepository
from desban.infrastructure.db.session import build_engine, build_session_factory
from desban.infrastructure.security.crypto import AESGCMCripto

app = typer.Typer()


@app.command()
def nuevo(
    telefono: str,
    motivo: Motivo = Motivo.VOLUMEN,
    nombre: str = "CLI",
    canal: str = "cli",
) -> None:
    async def _run() -> None:
        settings = get_settings()
        engine = build_engine(settings)
        factory = build_session_factory(engine)
        cripto = AESGCMCripto(settings.crypto_key_hex, settings.crypto_salt)
        async with factory() as session:
            uc = Intake(
                SqlaCasoRepository(session),
                SqlaClienteRepository(session),
                SqlaNumeroRepository(session),
                SqlaAuditoriaRepository(session),
                cripto,
            )
            data = IntakeIn(
                nombre_cliente=nombre,
                canal_contacto=canal,
                telefono=telefono,
                motivo=motivo,
            )
            r = await uc.execute(data)
            await session.commit()
        await engine.dispose()
        print(f"caso_id={r.caso.id} creado={r.creado}")

    asyncio.run(_run())


if __name__ == "__main__":
    app()