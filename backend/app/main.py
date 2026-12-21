
"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.health import router as health_router
from app.api.routes.memories import router as memories_router
from app.core.config import Settings
from app.repositories.firestore_memory import FirestoreMemoryRepository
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

    if memory_repository is not None:
        repository = memory_repository

    elif app_settings.storage_backend == "firestore":
        credentials_path = app_settings.google_application_credentials

        if not credentials_path:
            raise RuntimeError(
                "Firestore storage requires "
                "GOOGLE_APPLICATION_CREDENTIALS to be configured."
            )

        repository = FirestoreMemoryRepository(
            project_id=app_settings.firebase_project_id,
            credentials_path=credentials_path,
        )

    else:
        repository = InMemoryMemoryRepository()

    application.state.settings = app_settings
    application.state.memory_repository = repository

    application.add_middleware(
        CORSMiddleware,
        allow_origins=list(app_settings.cors_origins),
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    application.include_router(health_router)
    application.include_router(memories_router)

    return application


app = create_app()
