from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


def load_env() -> None:
    """
    Загружает переменные окружения из .env в корне проекта.
    .env может быть скрыт от агента через .cursorignore — это нормально.
    """
    root = Path(__file__).resolve().parents[2]
    env_path = root / ".env"
    if env_path.exists():
        # override=True чтобы пустое значение в .env (например OPENAI_API_KEY=)
        # реально очищало переменные окружения, которые могли остаться после прошлых запусков.
        load_dotenv(env_path, override=True)
    else:
        # fallback: если переменные уже заданы через окружение/IDE
        _ = os.environ

