from __future__ import annotations

import asyncio
from datetime import datetime

from desban.application.use_cases.metricas import CalcularMetricas
from desban.config import get_settings
from desban.domain.services.sla import SLA
from desban.infrastructure.db.repositories.casos import SqlaCasoRepository
from desban.infrastructure.db.session import build_engine, build_session_factory


async def main() -> None:
    settings = get_settings()
    engine = build_engine(settings)
    factory = build_session_factory(engine)
    async with factory() as session:
        repo = SqlaCasoRepository(session)
        metricas = await CalcularMetricas(repo).execute()
        print(f"Reporte {datetime.utcnow().isoformat()}")
        print(f"Total casos: {metricas.total_casos}")
        print(f"Por color: {metricas.por_color}")
        print(f"Tasa éxito global: {metricas.tasa_exito_global:.2%}")
        print(f"Tiempo medio: {metricas.tiempo_medio_horas:.1f}h")
        print(f"Reembolso total: {metricas.reembolso_total_centavos} centavos")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())