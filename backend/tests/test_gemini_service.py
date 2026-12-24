
"""Tests for the Gemini AI service."""

import asyncio
from unittest.mock import AsyncMock, Mock, patch

import pytest
import httpx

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
def test_service_configures_http_timeout():
    with patch("app.services.gemini.genai.Client") as mock_client:
        service = GeminiService(
            api_key="test-key",
            model="gemini-2.5-flash",
            timeout_ms=30000,
        )

    assert service.timeout_ms == 30000

    http_options = mock_client.call_args.kwargs["http_options"]
    assert http_options.timeout == 30000


def test_service_rejects_invalid_timeout():
    with pytest.raises(ValueError, match="positive integer"):
        GeminiService(
            api_key="test-key",
            model="gemini-2.5-flash",
            timeout_ms=0,
        )


def test_generate_reply_rejects_missing_response_text():
    service = create_test_service()
    service.client.aio.models.generate_content = AsyncMock(
        return_value=Mock(spec=[])
    )

    with pytest.raises(
        GeminiResponseError,
        match="empty response",
    ):
        asyncio.run(
            service.generate_reply(
                message=[],
                system_instruction="Be helpful.",
            )
        )

    service.client.aio.models.generate_content.assert_awaited_once()


def test_generate_reply_rejects_non_string_response_text():
    service = create_test_service()
    service.client.aio.models.generate_content = AsyncMock(
        return_value=Mock(text=123)
    )

    with pytest.raises(
        GeminiResponseError,
        match="empty response",
    ):
        asyncio.run(
            service.generate_reply(
                message=[],
                system_instruction="Be helpful.",
            )
        )
@pytest.mark.parametrize(
    "timeout_error",
    [
        httpx.TimeoutException("Request timed out"),
        TimeoutError("Operation timed out"),
    ],
)
def test_generate_reply_retries_timeout_errors(timeout_error):
    service = create_test_service()

    service.client.aio.models.generate_content = AsyncMock(
        side_effect=[
            timeout_error,
            Mock(text="Recovered response"),
        ]
    )

    with patch("app.services.gemini.asyncio.sleep", new_callable=AsyncMock):
        result = asyncio.run(
            service.generate_reply(
                message=[],
                system_instruction="Be helpful.",
            )
        )

    assert result == "Recovered response"
    assert service.client.aio.models.generate_content.await_count == 2


def test_generate_reply_uses_fallback_after_timeout_retries():
    service = create_test_service()

    service.client.aio.models.generate_content = AsyncMock(
        side_effect=[
            httpx.TimeoutException("Timed out"),
            httpx.TimeoutException("Timed out"),
            httpx.TimeoutException("Timed out"),
            Mock(text="Fallback response"),
        ]
    )

    with patch("app.services.gemini.asyncio.sleep", new_callable=AsyncMock):
        result = asyncio.run(
            service.generate_reply(
                message=[],
                system_instruction="Be helpful.",
            )
        )

    assert result == "Fallback response"

    calls = service.client.aio.models.generate_content.await_args_list

    assert len(calls) == 4
    assert calls[0].kwargs["model"] == service.model
    assert calls[1].kwargs["model"] == service.model
    assert calls[2].kwargs["model"] == service.model
    assert calls[3].kwargs["model"] == service.fallback_model
