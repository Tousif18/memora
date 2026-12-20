"""FastAPI application entry point."""

from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.core.config import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create the API application with explicit, testable configuration."""
    app_settings = settings or Settings.from_environment()
    application = FastAPI(
        title=app_settings.app_name,
        version=app_settings.api_version,
        description="Backend API for the Memora assistive-care companion prototype.",
    )
    application.include_router(health_router)
    return application


app = create_app()
