"""
Safe, atomic ZIP Update, Release Packager, and Rollback Engine for Bayan.

Key safeguards:
- Zip-Slip / path-traversal protection (rejects '..', absolute paths, symlinks)
- Optional manifest.json SHA-256 integrity verification
- Automatic detection of single top-level wrapper folder inside ZIPs
- Automatic pre-update backup ZIP saved in backups/ for 1-click rollback
- Preserves learner progress (app/data/progress.json) & custom templates across updates
"""

from __future__ import annotations

import hashlib
import io
import json
import shutil
import tempfile
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
VERSION_FILE = ROOT / "VERSION"
BACKUPS_DIR = ROOT / "backups"
DIST_DIR = ROOT / "dist"

MAX_ZIP_BYTES = 500 * 1024 * 1024  # 500 MB

# Paths allowed to be written by a ZIP update
ALLOWED_TOP_LEVEL = {
    "VERSION",
    "README.md",
    "pyproject.toml",
    "requirements.txt",
    "run.py",
    "run_qt.py",
    "install.py",
    "install.sh",
    "install.bat",
    "update_from_zip.py",
    "app",
    "qt_app",
    "static",
    "scripts",
}

# Paths preserved across program updates so user data is never wiped
PRESERVED_PATHS = {
    "app/data/progress.json",
    "app/data/settings.json",
    "app/data/levelc_custom_edits.json",
    "app/data/learning.json",
}
PRESERVED_PREFIXES = (
    "app/data/custom_templates/",
    "app/data/tts_cache/",
    "app/data/recordings/",
    "backups/",
    "dist/",
    ".venv/",
)

EXCLUDE_PACK_DIRS = {".venv", "venv", "__pycache__", ".git", "backups", "dist", ".pytest_cache"}


def get_version() -> str:
    if VERSION_FILE.exists():
        return VERSION_FILE.read_text(encoding="utf-8").strip() or "2.1.0"
    return "2.1.0"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _iter_project_files(include_user_data: bool = False) -> list[tuple[str, Path]]:
    """Collect distributable project files as (posix_rel_path, abs_path)."""
    files: list[tuple[str, Path]] = []
    for item in sorted(ROOT.iterdir()):
        if item.name in EXCLUDE_PACK_DIRS or item.name not in ALLOWED_TOP_LEVEL:
            continue
        if item.is_file():
            files.append((item.name, item))
        elif item.is_dir():
            for sub in sorted(item.rglob("*")):
                if not sub.is_file():
                    continue
                if any(part in EXCLUDE_PACK_DIRS for part in sub.parts):
                    continue
                if sub.suffix in {".pyc", ".pyo"}:
                    continue
                rel = sub.relative_to(ROOT).as_posix()
                if not include_user_data:
                    if rel in PRESERVED_PATHS or any(rel.startswith(p) for p in PRESERVED_PREFIXES):
                        continue
                files.append((rel, sub))
    return files


def build_release_zip(
    output_path: Path | None = None,
    *,
    version: str | None = None,
    notes: str = "Bayan Release-Paket (Installer & ZIP-Update-kompatibel)",
) -> dict[str, Any]:
    """Create a verifiable distributable ZIP archive with manifest.json + SHA-256 hashes."""
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    ver = (version or get_version()).strip()
    target = output_path or (DIST_DIR / f"bayan-arabic-v{ver}.zip")
    target.parent.mkdir(parents=True, exist_ok=True)

    project_files = _iter_project_files(include_user_data=False)
    checksums: dict[str, str] = {}

    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, abs_path in project_files:
            data = abs_path.read_bytes()
            if rel == "VERSION" and version:
                data = f"{ver}\n".encode("utf-8")
            checksums[rel] = _sha256_bytes(data)
            zf.writestr(rel, data)

        manifest = {
            "app": "bayan-arabic",
            "version": ver,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "min_python": "3.10",
            "notes": notes,
            "files_count": len(checksums),
            "checksums": checksums,
        }
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))

    return {
        "status": "built",
        "version": ver,
        "path": str(target),
        "filename": target.name,
        "size_bytes": target.stat().st_size,
        "files_count": len(checksums),
    }


def create_backup_zip(tag: str = "pre_update") -> dict[str, Any]:
    """Snapshot the current installation into backups/ before applying an update."""
    BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    ver = get_version()
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"backup_v{ver}_{tag}_{ts}.zip"
    target = BACKUPS_DIR / filename

    files = _iter_project_files(include_user_data=False)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, abs_path in files:
            zf.write(abs_path, arcname=rel)
        meta = {
            "app": "bayan-arabic",
            "version": ver,
            "backup_tag": tag,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        zf.writestr("manifest.json", json.dumps(meta, ensure_ascii=False, indent=2))

    return {
        "filename": filename,
        "path": str(target),
        "version": ver,
        "size_bytes": target.stat().st_size,
    }


def list_backups() -> list[dict[str, Any]]:
    BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    items: list[dict[str, Any]] = []
    for file in sorted(BACKUPS_DIR.glob("*.zip"), key=lambda p: p.stat().st_mtime, reverse=True):
        stat_info = file.stat()
        version = ""
        try:
            with zipfile.ZipFile(file, "r") as zf:
                if "manifest.json" in zf.namelist():
                    m = json.loads(zf.read("manifest.json").decode("utf-8"))
                    version = m.get("version", "")
        except Exception:
            pass
        items.append(
            {
                "filename": file.name,
                "version": version,
                "size_bytes": stat_info.st_size,
                "modified_at": datetime.fromtimestamp(stat_info.st_mtime, tz=timezone.utc).isoformat(),
            }
        )
    return items


def _normalize_zip_members(zf: zipfile.ZipFile) -> tuple[str, list[zipfile.ZipInfo]]:
    """
    Detect and strip an optional single wrapper directory (e.g. 'bayan-v2.2.0/')
    and reject unsafe archive paths or symlinks.
    """
    infos = [i for i in zf.infolist() if not i.is_dir()]
    if not infos:
        raise ValueError("Die ZIP-Datei enthält keine Dateien.")

    # Reject symlinks & traversal upfront
    clean_paths: list[str] = []
    for info in infos:
        # Check Unix symlink bit in external_attr
        mode = (info.external_attr >> 16) & 0o170000
        if mode == 0o120000:
            raise ValueError(f"Sicherheitsfehler: Symlink in ZIP nicht erlaubt ({info.filename}).")

        raw = info.filename.replace("\\", "/")
        if raw.startswith("/") or raw.startswith("~") or ":" in raw.split("/")[0]:
            raise ValueError(f"Unsicherer absoluter Pfad in ZIP: {info.filename}")
        parts = [p for p in raw.split("/") if p]
        if any(p == ".." for p in parts):
            raise ValueError(f"Unsicherer Pfad (Zip-Slip) erkannt: {info.filename}")
        clean_paths.append("/".join(parts))

    # Detect if every member shares a single wrapper directory not in ALLOWED_TOP_LEVEL
    top_dirs = {p.split("/")[0] for p in clean_paths if "/" in p}
    root_files = [p for p in clean_paths if "/" not in p]
    prefix = ""
    if not root_files and len(top_dirs) == 1:
        sole = next(iter(top_dirs))
        if sole not in ALLOWED_TOP_LEVEL:
            prefix = sole + "/"

    return prefix, infos


def apply_zip_update(
    source: bytes | Path,
    *,
    skip_backup: bool = False,
    allow_preserve_override: bool = False,
) -> dict[str, Any]:
    """Validate, back up, and safely apply a Bayan ZIP update archive."""
    old_version = get_version()
    raw_bytes = source.read_bytes() if isinstance(source, Path) else source
    if len(raw_bytes) > MAX_ZIP_BYTES:
        raise ValueError("ZIP-Archiv überschreitet das Limit von 500 MB.")

    try:
        zf = zipfile.ZipFile(io.BytesIO(raw_bytes), "r")
    except zipfile.BadZipFile as exc:
        raise ValueError("Ungültige oder beschädigte ZIP-Datei.") from exc

    with zf:
        bad_member = zf.testzip()
        if bad_member is not None:
            raise ValueError(f"Beschädigter ZIP-Eintrag: {bad_member}")

        prefix, infos = _normalize_zip_members(zf)

        # Map normalized relative paths -> ZipInfo
        member_map: dict[str, zipfile.ZipInfo] = {}
        for info in infos:
            rel = info.filename.replace("\\", "/").lstrip("/")
            if prefix and rel.startswith(prefix):
                rel = rel[len(prefix):]
            if not rel or rel.startswith("__MACOSX/"):
                continue
            member_map[rel] = info

        # Read and verify optional manifest.json
        manifest: dict[str, Any] = {}
        if "manifest.json" in member_map:
            try:
                manifest = json.loads(zf.read(member_map["manifest.json"]).decode("utf-8"))
            except Exception as exc:
                raise ValueError(f"manifest.json konnte nicht gelesen werden: {exc}") from exc

            checksums = manifest.get("checksums")
            if isinstance(checksums, dict):
                for rel_path, expected_hash in checksums.items():
                    if rel_path not in member_map:
                        raise ValueError(f"Datei aus manifest.json fehlt im ZIP: {rel_path}")
                    actual_hash = _sha256_bytes(zf.read(member_map[rel_path]))
                    if actual_hash != expected_hash:
                        raise ValueError(f"SHA-256 Prüfsummenfehler für {rel_path}.")

        # Stage all valid files into a temp directory first
        staged_files: list[tuple[str, Path]] = []
        skipped_files: list[str] = []

        with tempfile.TemporaryDirectory(prefix="bayan_update_") as tmp_dir_str:
            tmp_dir = Path(tmp_dir_str)
            for rel, info in member_map.items():
                if rel == "manifest.json":
                    continue
                top = rel.split("/")[0]
                if top not in ALLOWED_TOP_LEVEL:
                    skipped_files.append(rel)
                    continue
                if not allow_preserve_override and (
                    rel in PRESERVED_PATHS or any(rel.startswith(p) for p in PRESERVED_PREFIXES)
                ):
                    skipped_files.append(rel)
                    continue

                dest_stage = tmp_dir / rel
                dest_stage.parent.mkdir(parents=True, exist_ok=True)
                dest_stage.write_bytes(zf.read(info))
                staged_files.append((rel, dest_stage))

            if not staged_files:
                raise ValueError(
                    "Das ZIP-Archiv enthält keine gültigen Bayan-Projektdateien (z. B. app/, static/, VERSION)."
                )

            # Create rollback backup right before touching live files
            backup_info = None if skip_backup else create_backup_zip(tag="pre_update")

            python_changed = False
            template_changed = False
            for rel, staged_path in staged_files:
                final_dest = ROOT / rel
                # Double-check resolved path stays strictly inside ROOT
                resolved = final_dest.resolve()
                if ROOT.resolve() not in resolved.parents and resolved != ROOT.resolve():
                    raise ValueError(f"Zielpfad außerhalb des Projekts blockiert: {rel}")
                final_dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(staged_path, final_dest)
                if rel.endswith(".py"):
                    python_changed = True
                if rel == "app/data/arabic_level1_template.json":
                    template_changed = True

    new_version = get_version()
    if manifest.get("version") and not VERSION_FILE.exists():
        VERSION_FILE.write_text(f"{manifest['version']}\n", encoding="utf-8")
        new_version = manifest["version"]

    return {
        "status": "updated",
        "old_version": old_version,
        "new_version": new_version,
        "updated_files_count": len(staged_files),
        "skipped_files_count": len(skipped_files),
        "preserved_user_data": True,
        "python_code_changed": python_changed,
        "template_changed": template_changed,
        "restart_recommended": python_changed,
        "backup_file": backup_info["filename"] if backup_info else None,
        "release_notes": manifest.get("notes", ""),
    }


def fetch_and_apply_zip_url(url: str) -> dict[str, Any]:
    """Download an update ZIP from an HTTP(S) URL and apply it safely."""
    parsed = urllib.parse.urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Nur http:// oder https:// URLs sind für ZIP-Updates erlaubt.")
    req = urllib.request.Request(url.strip(), headers={"User-Agent": "Bayan-Updater/2.1"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read(MAX_ZIP_BYTES + 1)
        if len(data) > MAX_ZIP_BYTES:
            raise ValueError("Heruntergeladenes ZIP überschreitet 500 MB.")
    return apply_zip_update(data)


def rollback_to_backup(backup_filename: str) -> dict[str, Any]:
    """Restore the application from a saved backup ZIP inside backups/."""
    safe_name = Path(backup_filename).name
    backup_path = BACKUPS_DIR / safe_name
    if not backup_path.exists() or backup_path.suffix != ".zip":
        raise FileNotFoundError(f"Backup '{safe_name}' nicht gefunden.")
    result = apply_zip_update(backup_path, skip_backup=True)
    result["status"] = "rolled_back"
    result["restored_from"] = safe_name
    return result
