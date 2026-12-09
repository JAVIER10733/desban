from __future__ import annotations

import asyncio
import uuid

import typer

from desban.application.use_cases.cerrar import CerrarCaso, ResultadoCierre
from desban.config import get_settings
from desban.infrastructure.db.repositories.auditoria import SqlaAuditoriaRepository
from desban.infrastructure.db.repositories.casos import SqlaCasoRepository
from desban.infrastructure.db.session import build_engine, build_session_factory

app = typer.Typer()


@app.command()
def cerrar(caso_id: uuid.UUID, resultado: ResultadoCierre) -> None:
    async def _run() -> None:
        settings = get_settings()
        engine = build_engine(settings)
        factory = build_session_factory(engine)
        async with factory() as session:
            uc = CerrarCaso(
                SqlaCasoRepository(session),
                SqlaAuditoriaRepository(session),
            )
            out = await uc.execute(caso_id, resultado)
            await session.commit()
        await engine.dispose()
        print(out)

    asyncio.run(_run())


if __name__ == "__main__":
    app()