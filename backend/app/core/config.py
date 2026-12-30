import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str = "OpsBoard API"
    version: str = "1.0.0"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./opsboard.db")
    sample_interval: float = max(1.0, float(os.getenv("SAMPLE_INTERVAL", "5")))


settings = Settings()
