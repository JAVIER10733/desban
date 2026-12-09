from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from desban import __version__
from desban.config import Settings, get_settings
from desban.infrastructure.db.session import build_engine, build_session_factory
from desban.infrastructure.render.jinja_renderer import JinjaRenderer
from desban.interfaces.api.routers import acciones, casos, intake, metricas


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings: Settings = get_settings()
    engine = build_engine(settings)
    app.state.engine = engine
    app.state.session_factory = build_session_factory(engine)
    app.state.renderer = JinjaRenderer(Path(__file__).parent / "templates")
    try:
        yield
    finally:
        await engine.dispose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Desban",
        version=__version__,
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.api_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(intake.router)
    app.include_router(casos.router)
    app.include_router(acciones.router)
    app.include_router(metricas.router)

    @app.get("/health", tags=["health"])
    async def health() -> dict:
        return {"status": "ok", "version": __version__}

    return app


app = create_app()