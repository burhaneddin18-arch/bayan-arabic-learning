#!/usr/bin/env python3
"""
Unified Entrypoint for Bayan (بيان):
- Default: launches the Offline-First native Python Qt6 Desktop App (no network needed!)
- Optional `--web`: launches the optional FastAPI web server on port 8000
"""

from __future__ import annotations

import argparse
import os
import sys


def main() -> None:
    parser = argparse.ArgumentParser(description="Bayan (بيان) · Arabisch lernen")
    parser.add_argument("--web", action="store_true", help="Optionalen Web-Server (FastAPI) statt Qt-Desktop starten")
    parser.add_argument("--lang", choices=["de", "ar"], default=None, help="Startsprache (de oder ar)")
    parser.add_argument("--with-network", action="store_true", help="Optionale Netzwerk-Funktionen im Qt-Desktop aktivieren")
    parser.add_argument("--port", type=int, default=int(os.environ.get("BAYAN_PORT", "8000")), help="Port für --web")
    args = parser.parse_args()

    if args.web:
        import uvicorn

        host = os.environ.get("BAYAN_HOST", "0.0.0.0")
        print(f"\n  Bayan · Optionaler Web-Server läuft auf http://localhost:{args.port}\n")
        uvicorn.run("app.main:app", host=host, port=args.port, reload=False)
        return

    from PySide6.QtWidgets import QApplication
    from qt_app.main_window import BayanMainWindow

    app = QApplication(sys.argv)
    app.setApplicationName("Bayan")
    window = BayanMainWindow(
        initial_lang=args.lang,
        enable_network=(True if args.with_network else None),
    )
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
