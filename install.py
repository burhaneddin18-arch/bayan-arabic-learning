#!/usr/bin/env python3
"""
Cross-platform Installer for Bayan (بيان) · Arabisch lernen (Stufe 1).
- Verifies Python >= 3.10
- Copies project files when --target is provided (or installs in-place)
- Creates an isolated virtual environment (.venv) unless --no-venv is set
- Installs Python dependencies (and optional gTTS with --with-tts)
- Generates ready-to-use launch & ZIP-update scripts for Linux/macOS and Windows
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import stat
import subprocess
import sys
from pathlib import Path

MIN_PYTHON = (3, 10)
SOURCE_ROOT = Path(__file__).resolve().parent
EXCLUDE_COPY = {".venv", "venv", "__pycache__", ".git", "dist", "backups", ".pytest_cache"}


def read_version(root: Path) -> str:
    vf = root / "VERSION"
    return vf.read_text(encoding="utf-8").strip() if vf.exists() else "2.1.0"


def check_python() -> None:
    if sys.version_info < MIN_PYTHON:
        raise SystemExit(
            f"Fehler: Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+ erforderlich "
            f"(gefunden: {sys.version_info.major}.{sys.version_info.minor})."
        )


def copy_project(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        if item.name in EXCLUDE_COPY:
            continue
        target = dst / item.name
        if item.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(item, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy2(item, target)


def run_step(cmd: list[str], cwd: Path) -> None:
    print(f"  -> {' '.join(cmd)}")
    subprocess.run(cmd, cwd=str(cwd), check=True)


def create_launchers(install_dir: Path, python_exe: Path) -> None:
    is_win = platform.system().lower().startswith("win")

    # Unix launcher
    sh_launcher = install_dir / "start_bayan.sh"
    sh_launcher.write_text(
        f"""#!/usr/bin/env bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
exec "{python_exe}" "$DIR/run.py" "$@"
""",
        encoding="utf-8",
    )
    sh_launcher.chmod(sh_launcher.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    # Windows launcher
    bat_launcher = install_dir / "start_bayan.bat"
    win_py = install_dir / ".venv" / "Scripts" / "python.exe"
    py_cmd = str(win_py) if win_py.exists() or is_win else "python"
    bat_launcher.write_text(
        f"""@echo off
cd /d "%~dp0"
"{py_cmd}" "%~dp0run.py" %*
pause
""",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Installer für Bayan · Arabisch lernen")
    parser.add_argument(
        "--target",
        type=Path,
        default=None,
        help="Optionales Zielverzeichnis für die Installation (Standard: aktueller Projektordner)",
    )
    parser.add_argument(
        "--no-venv",
        action="store_true",
        help="Kein .venv erstellen (nutzt das aktuelle Python-Environment)",
    )
    parser.add_argument(
        "--with-network",
        action="store_true",
        help="Optional: Web-Server (FastAPI/Uvicorn) & Online-TTS (gTTS) mitinstallieren",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Abhängigkeiten nicht über pip nachladen (nur lokal installierte Pakete prüfen)",
    )
    args = parser.parse_args()

    check_python()
    install_dir = args.target.resolve() if args.target else SOURCE_ROOT
    version = read_version(SOURCE_ROOT)

    print(f"\n====================================================")
    print(f"  Bayan (بيان) Python-Qt Installer · Version {version}")
    print(f"====================================================")
    print(f"  Zielverzeichnis : {install_dir}")
    print(f"  Python          : {sys.version.split()[0]}")
    print(f"  Netzwerk-Extras : {'JA (Optional)' if args.with_network else 'NEIN (100 % Offline-First)'}")

    if args.target and install_dir != SOURCE_ROOT:
        print("\n[1/4] Kopiere Projektdateien...")
        copy_project(SOURCE_ROOT, install_dir)
    else:
        print("\n[1/4] In-Place-Installation im Projektordner...")

    (install_dir / "backups").mkdir(parents=True, exist_ok=True)
    (install_dir / "dist").mkdir(parents=True, exist_ok=True)
    (install_dir / "static" / "media" / "images").mkdir(parents=True, exist_ok=True)
    (install_dir / "static" / "media" / "audio").mkdir(parents=True, exist_ok=True)

    python_exe = Path(sys.executable)
    if not args.no_venv:
        venv_dir = install_dir / ".venv"
        print("\n[2/4] Erstelle virtuelle Python-Umgebung (.venv)...")
        if not venv_dir.exists():
            venv_cmd = [sys.executable, "-m", "venv"]
            if args.offline:
                venv_cmd.append("--system-site-packages")
            venv_cmd.append(str(venv_dir))
            run_step(venv_cmd, install_dir)
        python_exe = (
            venv_dir / "Scripts" / "python.exe"
            if platform.system().lower().startswith("win")
            else venv_dir / "bin" / "python"
        )
    else:
        print("\n[2/4] Überspringe .venv (--no-venv aktiv).")

    if not args.offline:
        print("\n[3/4] Installiere Python-Qt-Abhängigkeiten...")
        run_step([str(python_exe), "-m", "pip", "install", "--upgrade", "pip"], install_dir)
        run_step([str(python_exe), "-m", "pip", "install", "-r", "requirements.txt"], install_dir)
        if args.with_network:
            run_step(
                [str(python_exe), "-m", "pip", "install", "fastapi>=0.115.0", "uvicorn>=0.30.0", "python-multipart>=0.0.9", "gTTS>=2.5.1"],
                install_dir,
            )
    else:
        print("\n[3/4] Offline-Modus: prüfe PySide6 & Pydantic...")
        run_step(
            [str(python_exe), "-c", "import PySide6, pydantic; print('  Qt6 Offline-Pakete OK!')"],
            install_dir,
        )

    print("\n[4/4] Erstelle Start-Skripte (start_bayan.sh / start_bayan.bat)...")
    create_launchers(install_dir, python_exe)

    print(f"\nInstallation abgeschlossen! (Version {version})")
    print(f"  Desktop-App starten (Linux/macOS): {install_dir / 'start_bayan.sh'}")
    print(f"  Desktop-App starten (Windows)    : {install_dir / 'start_bayan.bat'}")
    print(f"  Optionaler Web-Modus             : {python_exe} {install_dir / 'run.py'} --web")
    print(f"  ZIP-Update (Offline CLI)         : {python_exe} {install_dir / 'update_from_zip.py'} <update.zip>\n")


if __name__ == "__main__":
    main()
