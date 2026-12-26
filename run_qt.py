#!/usr/bin/env python3
"""Launch Bayan (بيان) as a native Offline-First Python Qt6 Desktop Application."""

from __future__ import annotations

import argparse
import sys

from PySide6.QtWidgets import QApplication

from qt_app.main_window import BayanMainWindow


def main() -> None:
    parser = argparse.ArgumentParser(description="Bayan · Arabisch lernen (Python Qt6 Offline-First)")
    parser.add_argument("--lang", choices=["de", "ar"], default=None, help="Startsprache der Oberfläche (de oder ar)")
    parser.add_argument("--with-network", action="store_true", help="Optionale Netzwerk-Funktionen beim Start aktivieren")
    args = parser.parse_args()

    app = QApplication(sys.argv)
    app.setApplicationName("Bayan")
    app.setOrganizationName("BayanArabic")

    window = BayanMainWindow(
        initial_lang=args.lang,
        enable_network=(True if args.with_network else None),
    )
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
