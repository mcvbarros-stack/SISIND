"""Ponto de entrada da API FastAPI do SISIND."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.auth_router import router as auth_router
from app.core.config import get_settings
from app.modules.cadastro.router import router as cadastro_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("sisind")


def create_app() -> FastAPI:
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "API do SISIND (Sistema de Acompanhamento dos Povos Indígenas). "
            "Monólito modular com PostgreSQL + PostGIS e schemas separados por módulo."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
    )

    allow_origin_regex = (
        r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"
        if settings.environment == "development"
        else None
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_origin_regex=allow_origin_regex,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.get("/health", tags=["Sistema"])
    async def health_check() -> dict[str, str]:
        return {
            "status": "ok",
            "service": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
        }

    application.include_router(auth_router, prefix="/api/v1")
    application.include_router(cadastro_router, prefix="/api/v1")

    return application


app = create_app()
