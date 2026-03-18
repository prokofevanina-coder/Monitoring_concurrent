from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    """
    Упрощённая сборка desktop-wrapper.
    В рамках ДЗ достаточно собрать exe, который открывает web UI в браузере
    и поднимает FastAPI локально (через python -m uvicorn).
    """
    root = Path(__file__).resolve().parent
    entry = root / "desktop_app.py"
    if not entry.exists():
        print("desktop_app.py not found")
        return 1

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--name",
        "competitionmonitor",
        "--add-data",
        "frontend;frontend",
        str(entry),
    ]
    print("Running:", " ".join(cmd))
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())

