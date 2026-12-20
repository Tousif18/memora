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

    @classmethod
    def from_environment(cls) -> "Settings":
        return cls(
            app_name=os.getenv("MEMORA_APP_NAME", "Memora API"),
            environment=os.getenv("MEMORA_ENVIRONMENT", "development"),
            api_version=os.getenv("MEMORA_API_VERSION", "0.1.0"),
        )
