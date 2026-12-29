"""Loads the bundled Arabic font, so that vowel signs look the same on every computer."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QFontDatabase

FONT_DIR = Path(__file__).resolve().parent.parent / "static" / "fonts"
ARABIC_FONT = "Amiri"
_loaded = False


def load_fonts() -> None:
    global _loaded
    if not _loaded:
        for file in sorted(FONT_DIR.glob("*.ttf")):
            QFontDatabase.addApplicationFont(str(file))
        _loaded = True
