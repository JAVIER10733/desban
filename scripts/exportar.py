from __future__ import annotations

import asyncio
import csv
from pathlib import Path

from desban.config import get_settings
from desban.infrastructure.db.repositories.casos import SqlaCasoRepository
from desban.infrastructure.db.session import build_engine, build_session_factory


async def main() -> None:
    settings = get_settings()
    engine = build_engine(settings)
    factory = build_session_factory(engine)
    out = Path("var/exports/casos.csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    async with factory() as session:
        repo = SqlaCasoRepository(session)
        casos = await repo.listar()
        with out.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "id", "numero_id", "motivo", "estado", "semaforo",
                "precio_centavos", "reembolso_pct", "creado_en", "cerrado_en",
            ])
            for c in casos:
                writer.writerow([
                    c.id, c.numero_id, c.motivo.value, c.estado.nombre.value,
                    c.semaforo.color.value if c.semaforo else "",
                    c.precio_centavos, c.reembolso_pct,
                    c.creado_en.isoformat(), c.cerrado_en.isoformat() if c.cerrado_en else "",
                ])
    await engine.dispose()
    print(f"export: {out}")


if __name__ == "__main__":
    asyncio.run(main())