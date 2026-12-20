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

        return cls(
            app_name=os.getenv("MEMORA_APP_NAME", "Memora API"),
            environment=environment,
            api_version=os.getenv("MEMORA_API_VERSION", "0.1.0"),
            allow_dev_identity=(
                allow_dev_identity and environment == "development"
            ),
        )
