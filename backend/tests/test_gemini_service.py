
"""Tests for the Gemini AI service."""

import asyncio
from unittest.mock import AsyncMock, Mock, patch

import pytest

from app.services.gemini import (
    GeminiResponseError,
    GeminiService,
)


class MockAPIError(Exception):
    """Mock Google API error with an HTTP status code."""

    def __init__(self, code: int):
        super().__init__(f"Mock API error: {code}")
        self.code = code


def create_test_service():
    """Create a Gemini service without initializing the real API client."""

    service = GeminiService.__new__(GeminiService)
    service.model = "gemini-2.5-flash"
    service.fallback_model = "gemini-3.8-flash"

    service.client = Mock()
    service.client.aio.models.generate_content = AsyncMock()

    return service


def test_service_requires_api_key():
    with pytest.raises(ValueError, match="API key is required"):
        GeminiService(api_key="", model="gemini-3.8-flash")


def test_service_requires_model():
    with pytest.raises(ValueError, match="model is required"):
        GeminiService(api_key="test-key", model="")


def test_generate_reply_returns_text():
    service = create_test_service()
    service.client.aio.models.generate_content = AsyncMock(
        return_value=Mock(text="Hello! How are you today?")
    )

    reply = asyncio.run(
        service.generate_reply(
            message="Hello",
            system_instruction="You are a helpful companion.",
        )
    )

    assert reply == "Hello! How are you today?"
    service.client.aio.models.generate_content.assert_awaited_once()


def test_generate_reply_strips_whitespace():
    service = create_test_service()
    service.client.aio.models.generate_content = AsyncMock(
        return_value=Mock(text="  Hello there!  ")
    )

    reply = asyncio.run(
        service.generate_reply(
            message="Hi",
            system_instruction="Be helpful.",
        )
    )

    assert reply == "Hello there!"


def test_generate_reply_rejects_empty_response():
    service = create_test_service()
    service.client.aio.models.generate_content = AsyncMock(
        return_value=Mock(text="   ")
    )

    with pytest.raises(
        GeminiResponseError,
        match="empty response",
    ):
        asyncio.run(
            service.generate_reply(
                message="Hello",
                system_instruction="Be helpful.",
            )
        )


def test_generate_reply_uses_fallback_after_primary_retries():
    service = create_test_service()

    service.client.aio.models.generate_content = AsyncMock(
        side_effect=[
            MockAPIError(503),
            MockAPIError(503),
            MockAPIError(503),
            Mock(text="Fallback model response."),
        ]
    )

    with patch(
        "app.services.gemini.asyncio.sleep",
        new_callable=AsyncMock,
    ):
        reply = asyncio.run(
            service.generate_reply(
                message="Hello",
                system_instruction="Be helpful.",
            )
        )

    assert reply == "Fallback model response."

    calls = service.client.aio.models.generate_content.await_args_list

    assert len(calls) == 4
    assert [call.kwargs["model"] for call in calls] == [
        "gemini-2.5-flash",
        "gemini-2.5-flash",
        "gemini-2.5-flash",
        "gemini-3.8-flash",
    ]


def test_generate_reply_does_not_use_fallback_on_permanent_error():
    service = create_test_service()

    service.client.aio.models.generate_content = AsyncMock(
        side_effect=MockAPIError(400)
    )

    with pytest.raises(MockAPIError):
        asyncio.run(
            service.generate_reply(
                message="Hello",
                system_instruction="Be helpful.",
            )
        )

    service.client.aio.models.generate_content.assert_awaited_once()


def test_generate_reply_does_not_use_fallback_when_primary_succeeds():
    service = create_test_service()

    service.client.aio.models.generate_content = AsyncMock(
        return_value=Mock(text="Primary model response.")
    )

    reply = asyncio.run(
        service.generate_reply(
            message="Hello",
            system_instruction="Be helpful.",
        )
    )

    assert reply == "Primary model response."

    service.client.aio.models.generate_content.assert_awaited_once()

    call = service.client.aio.models.generate_content.await_args
    assert call.kwargs["model"] == "gemini-2.5-flash"
