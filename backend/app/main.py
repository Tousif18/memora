
"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.chat import router as chat_router
from app.api.routes.health import router as health_router
from app.api.routes.memories import router as memories_router
from app.api.routes.reminders import router as reminders_router
from app.core.config import Settings
from app.repositories.chat import ConversationRepository
from app.repositories.chat_in_memory import InMemoryChatRepository
from app.repositories.firestore_chat import FirestoreChatRepository
from app.repositories.firestore_memory import FirestoreMemoryRepository
from app.repositories.firestore_reminder import FirestoreReminderRepository
from app.repositories.memory import MemoryRepository
from app.repositories.memory_in_memory import InMemoryMemoryRepository
from app.repositories.reminder import ReminderRepository
from app.repositories.reminder_in_memory import InMemoryReminderRepository
from app.services.gemini import GeminiService


def create_app(
    settings: Settings | None = None,
    memory_repository: MemoryRepository | None = None,
    chat_repository: ConversationRepository | None = None,
    reminder_repository: ReminderRepository | None = None,
) -> FastAPI:
    """Create the API application with injectable dependencies."""

    app_settings = settings or Settings.from_environment()

    if (
        app_settings.environment == "production"
        and app_settings.storage_backend != "firestore"
    ):
        raise RuntimeError(
            "Production environment requires Firestore storage. "
            "In-memory storage is not permitted in production."
        )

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
        repository = FirestoreMemoryRepository(
            project_id=app_settings.firebase_project_id,
            credentials_path=app_settings.google_application_credentials,
        )

    else:
        repository = InMemoryMemoryRepository()

    if chat_repository is not None:
        conversation_repository = chat_repository

    elif isinstance(repository, FirestoreMemoryRepository):
        conversation_repository = FirestoreChatRepository(repository)

    else:
        conversation_repository = InMemoryChatRepository()

    if reminder_repository is not None:
        configured_reminder_repository = reminder_repository

    elif isinstance(repository, FirestoreMemoryRepository):
        configured_reminder_repository = FirestoreReminderRepository(
            repository
        )

    else:
        configured_reminder_repository = InMemoryReminderRepository()

    gemini_service = None

    if app_settings.gemini_api_key:
        gemini_service = GeminiService(
            api_key=app_settings.gemini_api_key,
            model=app_settings.gemini_model,
            timeout_ms=app_settings.gemini_timeout_ms,
        )

    application.state.settings = app_settings
    application.state.memory_repository = repository
    application.state.chat_repository = conversation_repository
    application.state.reminder_repository = configured_reminder_repository
    application.state.gemini_service = gemini_service

    application.add_middleware(
        CORSMiddleware,
        allow_origins=list(app_settings.cors_origins),
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    application.include_router(health_router)
    application.include_router(memories_router)
    application.include_router(chat_router)
    application.include_router(reminders_router)

    return application


app = create_app()
