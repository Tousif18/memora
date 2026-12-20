"""FastAPI application entry point."""

from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.memories import router as memories_router
from app.core.config import Settings
from app.repositories.memory import MemoryRepository
from app.repositories.memory_in_memory import InMemoryMemoryRepository


def create_app(
    settings: Settings | None = None,
    memory_repository: MemoryRepository | None = None,
) -> FastAPI:
    """Create the API application with injectable dependencies."""

    app_settings = settings or Settings.from_environment()

    application = FastAPI(
        title=app_settings.app_name,
        version=app_settings.api_version,
        description=(
            "Backend API for the Memora assistive-care companion prototype."
        ),
    )

    application.state.settings = app_settings
    application.state.memory_repository = (
        memory_repository
        if memory_repository is not None
        else InMemoryMemoryRepository()
    )

    application.include_router(health_router)
    application.include_router(memories_router)

    return application


app = create_app()
