
"""Tests for production application configuration."""

import pytest

from app.core.config import Settings
from app.main import (
    FirestoreChatRepository,
    FirestoreMemoryRepository,
    FirestoreReminderRepository,
    create_app,
)


def test_production_rejects_in_memory_storage():
    """Production must never start with in-memory storage."""

    settings = Settings(
        environment="production",
        storage_backend="memory",
    )

    with pytest.raises(
        RuntimeError,
        match="Production environment requires Firestore storage",
    ):
        create_app(settings=settings)


def test_production_firestore_accepts_adc_configuration(monkeypatch):
    """Production Firestore startup must not require a JSON key path."""

    received_credentials_path = []

    def mock_repository_init(
        self,
        project_id,
        credentials_path=None,
        timeout=10.0,
    ):
        received_credentials_path.append(credentials_path)

    monkeypatch.setattr(
        FirestoreMemoryRepository,
        "__init__",
        mock_repository_init,
    )

    monkeypatch.setattr(
        "app.main.FirestoreChatRepository",
        lambda repository: object(),
    )

    monkeypatch.setattr(
        "app.main.FirestoreReminderRepository",
        lambda repository: object(),
    )

    settings = Settings(
        environment="production",
        storage_backend="firestore",
        google_application_credentials=None,
    )

    application = create_app(settings=settings)

    assert isinstance(
        application.state.memory_repository,
        FirestoreMemoryRepository,
    )
    assert received_credentials_path == [None]
