from __future__ import annotations

import os
import socket
import sys
import time
import tempfile
import traceback
import threading
from pathlib import Path

import uvicorn
from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QApplication, QMessageBox, QPushButton, QVBoxLayout, QWidget

from backend.main import app as fastapi_app


def _is_server_up(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=0.4):
            return True
    except Exception:
        return False


def _acquire_single_instance_lock() -> bool:
    """
    Best-effort single-instance lock.
    If lock can't be acquired, assume another instance is running.
    """
    lock_path = Path(tempfile.gettempdir()) / "competitionmonitor.lock"
    try:
        # exclusive create; will fail if file already exists
        fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_RDWR)
        os.write(fd, str(os.getpid()).encode("utf-8"))
        # keep fd open for lifetime of process
        return True
    except FileExistsError:
        return False
    except Exception:
        # if anything unexpected happens, do not block запуск
        return True


def main() -> int:
    env = os.environ.copy()

    host = env.get("API_HOST", "127.0.0.1")
    port = env.get("API_PORT", "8000")
    port_int = int(port)
    url = f"http://{host}:{port_int}/"

    lock_path = Path(tempfile.gettempdir()) / "competitionmonitor.lock"

    # If lock exists but server is not up -> stale lock, remove it.
    if lock_path.exists() and not _is_server_up(host, port_int):
        try:
            lock_path.unlink(missing_ok=True)  # type: ignore[arg-type]
        except Exception:
            pass

    if not _acquire_single_instance_lock():
        # Another instance likely running; open UI and exit.
        QDesktopServices.openUrl(QUrl(url))
        return 0

    app = QApplication(sys.argv)

    try:
        server: uvicorn.Server | None = None
        server_thread: threading.Thread | None = None

        # Start backend only if needed (inside this process).
        if not _is_server_up(host, port_int):
            config = uvicorn.Config(
                app=fastapi_app,
                host=host,
                port=port_int,
                log_level="info",
                access_log=False,
            )
            server = uvicorn.Server(config=config)

            def run_server() -> None:
                server.run()

            server_thread = threading.Thread(target=run_server, daemon=True)
            server_thread.start()

        win = QWidget()
        win.setWindowTitle("competitionmonitor")
        layout = QVBoxLayout(win)

        btn = QPushButton("Открыть приложение (UI)")
        layout.addWidget(btn)

        def open_ui() -> None:
            QDesktopServices.openUrl(QUrl(url))

        btn.clicked.connect(open_ui)

        time.sleep(1.2)
        open_ui()

        def cleanup() -> None:
            if server is not None:
                try:
                    server.should_exit = True
                except Exception:
                    pass
            try:
                lock_path.unlink(missing_ok=True)  # type: ignore[arg-type]
            except Exception:
                pass

        app.aboutToQuit.connect(cleanup)
        win.show()
        return app.exec()

    except Exception as e:
        log_path = Path(tempfile.gettempdir()) / "competitionmonitor-error.txt"
        try:
            log_path.write_text(traceback.format_exc(), encoding="utf-8")
        except Exception:
            pass
        QMessageBox.critical(
            None,
            "competitionmonitor error",
            f"Приложение не запустилось: {e}\n\nЛог: {log_path}",
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

