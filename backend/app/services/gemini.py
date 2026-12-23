
"""Gemini AI client with automatic model fallback."""

import asyncio
import logging

from google import genai
from google.genai import types


logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

MAX_ATTEMPTS = 3
INITIAL_RETRY_DELAY_SECONDS = 1

DEFAULT_FALLBACK_MODEL = "gemini-3.8-flash"


class GeminiResponseError(Exception):
    """Raised when Gemini does not return usable text."""


class GeminiService:
    """Provides asynchronous generation with model fallback."""

    def __init__(
        self,
        api_key: str,
        model: str,
        fallback_model: str | None = DEFAULT_FALLBACK_MODEL,
    ) -> None:
        if not api_key.strip():
            raise ValueError("Gemini API key is required.")

        if not model.strip():
            raise ValueError("Gemini model is required.")

        if fallback_model and not fallback_model.strip():
            raise ValueError("Fallback model cannot be blank.")

        self.model = model.strip()
        self.fallback_model = (
            fallback_model.strip()
            if fallback_model
            else None
        )

        if self.fallback_model == self.model:
            self.fallback_model = None

        self.client = genai.Client(api_key=api_key)

    @staticmethod
    def _is_retryable_error(exc: Exception) -> bool:
        """Identify temporary provider failures."""

        status_code = getattr(
            exc,
            "code",
            getattr(exc, "status_code", None),
        )

        try:
            return int(status_code) in RETRYABLE_STATUS_CODES
        except (TypeError, ValueError):
            return False

    async def _generate_with_retries(
        self,
        model: str,
        message: str,
        system_instruction: str,
    ) -> str:
        """Generate using one model with bounded retries."""

        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                response = await self.client.aio.models.generate_content(
                    model=model,
                    contents=message,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.7,
                        max_output_tokens=512,
                    ),
                )

                reply = response.text

                if not reply or not reply.strip():
                    raise GeminiResponseError(
                        "Gemini returned an empty response."
                    )

                return reply.strip()

            except GeminiResponseError:
                raise

            except Exception as exc:
                if (
                    not self._is_retryable_error(exc)
                    or attempt == MAX_ATTEMPTS
                ):
                    logger.warning(
                        "Gemini model %s failed on attempt %s/%s.",
                        model,
                        attempt,
                        MAX_ATTEMPTS,
                    )
                    raise

                delay = INITIAL_RETRY_DELAY_SECONDS * (2 ** (attempt - 1))

                logger.warning(
                    "Gemini model %s temporarily unavailable. "
                    "Attempt %s/%s; retrying in %s seconds.",
                    model,
                    attempt,
                    MAX_ATTEMPTS,
                    delay,
                )

                await asyncio.sleep(delay)

        raise RuntimeError("Gemini retry loop ended unexpectedly.")

    async def generate_reply(
        self,
        message: str,
        system_instruction: str,
    ) -> str:
        """Generate a response, switching models after temporary failures."""

        try:
            reply = await self._generate_with_retries(
                model=self.model,
                message=message,
                system_instruction=system_instruction,
            )

            logger.info(
                "Memora response generated using primary model %s.",
                self.model,
            )

            return reply

        except Exception as primary_error:
            if (
                getattr(self, "fallback_model", None) is None
                or not self._is_retryable_error(primary_error)
            ):
                raise

            logger.warning(
                "Primary Gemini model %s exhausted retries. "
                "Switching to fallback model %s.",
                self.model,
                self.fallback_model,
            )

        reply = await self._generate_with_retries(
            model=self.fallback_model,
            message=message,
            system_instruction=system_instruction,
        )

        logger.info(
            "Memora response generated using fallback model %s.",
            self.fallback_model,
        )

        return reply
