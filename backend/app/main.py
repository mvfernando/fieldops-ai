from fastapi import FastAPI

from app.api.routes import analysis, health, observations
from app.core.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(title=settings.app_name, version="0.1.0")
    application.include_router(health.router, prefix=settings.api_prefix)
    application.include_router(analysis.router, prefix=settings.api_prefix)
    application.include_router(observations.router, prefix=settings.api_prefix)
    return application


app = create_app()
