
"""Application configuration.

Keep secrets out of source control. Environment-specific settings are loaded
when the application is created, not at import time.
"""

import os
from dataclasses import dataclass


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
            cors_origins=cors_origins,
        )
