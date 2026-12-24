
"""Application configuration.

Keep secrets out of source control. Environment-specific settings are loaded
when the application is created, not at import time.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


# Load backend/.env without overriding explicitly configured environment vars.
BACKEND_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=BACKEND_ENV_FILE, override=False)


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str = "Memora API"
    environment: str = "development"
    api_version: str = "0.1.0"
    allow_dev_identity: bool = False
    firebase_project_id: str = "memora-5e25c"

    # Storage configuration
    storage_backend: str = "memory"
    google_application_credentials: str | None = None

    # Gemini configuration
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-2.5-flash"
    gemini_timeout_ms: int = 30_000

    cors_origins: tuple[str, ...] = (
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    )

    @classmethod
    def from_environment(cls) -> "Settings":
        environment = os.getenv(
            "MEMORA_ENVIRONMENT",
            "development",
        ).strip().lower()

        allow_dev_identity = (
            os.getenv("MEMORA_ALLOW_DEV_IDENTITY", "false")
            .strip()
            .lower()
            == "true"
        )

        storage_backend = os.getenv(
            "MEMORA_STORAGE_BACKEND",
            "memory",
        ).strip().lower()

        if storage_backend not in {"memory", "firestore"}:
            raise ValueError(
                "MEMORA_STORAGE_BACKEND must be 'memory' or 'firestore'."
            )

        credentials_path = os.getenv(
            "GOOGLE_APPLICATION_CREDENTIALS"
        )

        gemini_api_key = os.getenv("GEMINI_API_KEY")
        gemini_model = os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash",
        ).strip()

        gemini_timeout_raw = os.getenv(
            "GEMINI_TIMEOUT_MS",
            "30000",
        ).strip()

        try:
            gemini_timeout_ms = int(gemini_timeout_raw)
        except ValueError as exc:
            raise ValueError(
                "GEMINI_TIMEOUT_MS must be a positive integer."
            ) from exc

        if gemini_timeout_ms <= 0:
            raise ValueError(
                "GEMINI_TIMEOUT_MS must be a positive integer."
            )

        cors_origins = tuple(
            origin.strip()
            for origin in os.getenv(
                "MEMORA_CORS_ORIGINS",
                "http://localhost:5173,http://127.0.0.1:5173",
            ).split(",")
            if origin.strip()
        )

        return cls(
            app_name=os.getenv("MEMORA_APP_NAME", "Memora API"),
            environment=environment,
            api_version=os.getenv("MEMORA_API_VERSION", "0.1.0"),
            allow_dev_identity=(
                allow_dev_identity and environment == "development"
            ),
            firebase_project_id=os.getenv(
                "FIREBASE_PROJECT_ID",
                "memora-5e25c",
            ).strip(),
            storage_backend=storage_backend,
            google_application_credentials=(
                credentials_path.strip()
                if credentials_path and credentials_path.strip()
                else None
            ),
            gemini_api_key=(
                gemini_api_key.strip()
                if gemini_api_key and gemini_api_key.strip()
                else None
            ),
            gemini_model=gemini_model,
            gemini_timeout_ms=gemini_timeout_ms,
            cors_origins=cors_origins,
        )
