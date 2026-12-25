#!/usr/bin/env python3
"""Build a clean, verifiable release ZIP archive (with manifest.json + SHA-256 checksums)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.updater import build_release_zip, get_version


def main() -> None:
    parser = argparse.ArgumentParser(description="Erstellt ein Bayan Release- & Update-ZIP-Paket")
    parser.add_argument("--version", default=None, help="Versionsnummer für das Paket (Standard: VERSION-Datei)")
    parser.add_argument("--notes", default="Bayan Release-Paket mit Installer & ZIP-Updater", help="Release-Hinweise")
    parser.add_argument("--output", type=Path, default=None, help="Optionaler Ausgabepfad für das .zip")
    args = parser.parse_args()

    info = build_release_zip(output_path=args.output, version=args.version or get_version(), notes=args.notes)
    print(f"Release-ZIP erstellt: {info['path']}")
    print(f"  Version : v{info['version']}")
    print(f"  Dateien : {info['files_count']}")
    print(f"  Größe   : {info['size_bytes'] / 1024:.1f} KB")


if __name__ == "__main__":
    main()
