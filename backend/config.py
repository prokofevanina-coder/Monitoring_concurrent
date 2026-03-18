from __future__ import annotations

import os
from dataclasses import dataclass

from backend.utils.env import load_env


load_env()


@dataclass(frozen=True)
class Settings:
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))

    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    proxy_api_key: str | None = os.getenv("PROXY_API_KEY") or None
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    openai_vision_model: str = os.getenv("OPENAI_VISION_MODEL", "gpt-4o-mini")

    selenium_headless: bool = os.getenv("SELENIUM_HEADLESS", "true").strip().lower() in {
        "1",
        "true",
        "yes",
        "y",
        "on",
    }

    # URL конкурентов для демо-парсинга (можно расширять)
    competitors: dict[str, str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "competitors",
            {
                "radislav_gandapas": "https://radislavgandapas.com",
                "dmitry_semin": "https://dmitriysemin.ru",
            },
        )


settings = Settings()

