from __future__ import annotations

import asyncio

import typer

from desban.config import get_settings
from desban.infrastructure.db.repositories.casos import SqlaCasoRepository
from desban.infrastructure.db.session import build_engine, build_session_factory

app = typer.Typer()


@app.command()
def cola() -> None:
    async def _run() -> None:
        settings = get_settings()
        engine = build_engine(settings)
        factory = build_session_factory(engine)
        async with factory() as session:
            repo = SqlaCasoRepository(session)
            casos = await repo.listar()
            for c in casos:
                print(
                    f"{c.id} | {c.estado.nombre.value:12} | "
                    f"{(c.semaforo.color.value if c.semaforo else '-'):8} | "
                    f"{c.motivo.value}"
                )
        await engine.dispose()

    asyncio.run(_run())


if __name__ == "__main__":
    app()