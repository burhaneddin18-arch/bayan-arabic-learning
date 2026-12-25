#!/usr/bin/env python3
"""CLI tool to update Bayan from a local ZIP file, remote ZIP URL, or rollback to a backup."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.updater import (
    apply_zip_update,
    fetch_and_apply_zip_url,
    get_version,
    list_backups,
    rollback_to_backup,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Bayan ZIP-Updater (CLI)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("zip_path", nargs="?", type=Path, help="Pfad zu einer lokalen Update-ZIP-Datei")
    group.add_argument("--url", type=str, help="HTTP(S)-URL zu einer Update-ZIP-Datei")
    group.add_argument("--rollback", type=str, metavar="BACKUP_ZIP", help="Backup aus backups/ wiederherstellen")
    group.add_argument("--list-backups", action="store_true", help="Alle gespeicherten Backups auflisten")
    group.add_argument("--version", action="store_true", help="Aktuelle installierte Version anzeigen")
    args = parser.parse_args()

    if args.version:
        print(f"Bayan Version: {get_version()}")
        return

    if args.list_backups:
        backups = list_backups()
        if not backups:
            print("Keine Backups vorhanden.")
            return
        for b in backups:
            print(f"  - {b['filename']} (v{b['version'] or '?'}, {b['size_bytes']} Bytes)")
        return

    if args.rollback:
        res = rollback_to_backup(args.rollback)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    if args.url:
        res = fetch_and_apply_zip_url(args.url)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    if not args.zip_path or not args.zip_path.exists():
        raise SystemExit(f"Fehler: ZIP-Datei nicht gefunden: {args.zip_path}")

    res = apply_zip_update(args.zip_path)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if res.get("restart_recommended"):
        print("\nHinweis: Python-Dateien wurden aktualisiert — bitte Bayan neu starten.")


if __name__ == "__main__":
    main()
