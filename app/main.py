"""FastAPI application for Bayan – Complete Arabic Language Learning Program & Template System."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.media_service import (
    detect_tts_capabilities,
    fetch_remote_media,
    generate_arabic_tts,
    save_uploaded_audio,
    save_uploaded_image,
)
from app.models import (
    CarouselFilterRequest,
    LevelCEditRequest,
    MediaUrlFetchRequest,
    ProgressUpdateRequest,
    TtsGenerateRequest,
    WordCreateRequest,
    WordPairCreateRequest,
    ZipUrlUpdateRequest,
)
from app.template_store import TemplateStore
from app.updater import (
    apply_zip_update,
    build_release_zip,
    fetch_and_apply_zip_url,
    get_version,
    list_backups,
    rollback_to_backup,
)

ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT / "static"

app = FastAPI(
    title="Bayan (بيان) · Arabisch lernen — Sprachen-Lernsystem",
    description="Komplettes Python-Programm zum Arabischlernen (Stufe 1) mit Installer & sicherem ZIP-Updater.",
    version=get_version(),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

store = TemplateStore()
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health() -> dict[str, Any]:
    tpl = store.get_template()
    l2 = store.get_level2_stories()
    lb = store.get_levelb_nasreddin()
    lc = store.get_levelc_ibnaqil()
    letters = tpl.get("letters", [])
    return {
        "status": "ok",
        "version": get_version(),
        "python_version": sys.version.split()[0],
        "template_id": tpl.get("id"),
        "bilingual": True,
        "letters_count": len(letters),
        "words_count": sum(len(l.get("words", [])) for l in letters),
        "word_pairs_count": len(tpl.get("word_pairs", [])),
        "level2_stories_count": len(l2.get("stories", [])),
        "levelb_anecdotes_count": len(lb.get("anecdotes", [])),
        "levelc_chapters_count": len(lc.get("chapters", [])),
        "progress": store.get_progress(),
        "backups_count": len(list_backups()),
        "capabilities": detect_tts_capabilities(),
    }


@app.get("/api/template")
async def get_template() -> dict[str, Any]:
    return store.get_template()


@app.get("/api/level2/stories")
async def get_level2_stories() -> dict[str, Any]:
    return store.get_level2_stories()


@app.get("/api/levelb/nasreddin")
async def get_levelb_nasreddin() -> dict[str, Any]:
    return store.get_levelb_nasreddin()


@app.get("/api/levelc/ibnaqil")
async def get_levelc_ibnaqil() -> dict[str, Any]:
    return store.get_levelc_ibnaqil()


@app.post("/api/levelc/edits")
async def save_levelc_edits(req: LevelCEditRequest) -> dict[str, Any]:
    sharh_patch = {
        k: getattr(req, k)
        for k in (
            "summary_de",
            "summary_ar",
            "key_rule_de",
            "key_rule_ar",
            "deep_logic_de",
            "pitfall_de",
            "reading_tip_de",
            "verse_commentaries_de",
        )
        if getattr(req, k) is not None
    }
    ch = store.save_levelc_edits(
        req.chapter_id,
        verse_index=req.verse_index,
        verse_de=req.verse_de,
        verse_latin=req.verse_latin,
        sharh_patch=sharh_patch or None,
    )
    return {"status": "saved", "chapter": ch}


@app.delete("/api/levelc/edits/{chapter_id}")
async def reset_levelc_edits(chapter_id: str) -> dict[str, Any]:
    ch = store.reset_levelc_chapter_edits(chapter_id)
    return {"status": "reset", "chapter": ch}


@app.get("/api/progress")
async def get_progress() -> dict[str, Any]:
    return store.get_progress()


@app.post("/api/progress")
async def update_progress(req: ProgressUpdateRequest) -> dict[str, Any]:
    return store.save_progress(req)


@app.get("/api/templates")
async def list_templates() -> list[dict[str, str]]:
    return store.list_templates()


@app.get("/api/template/export")
async def export_template() -> JSONResponse:
    tpl = store.get_template()
    return JSONResponse(
        content=tpl,
        headers={"Content-Disposition": f'attachment; filename="{tpl.get("id", "template")}.json"'},
    )


@app.post("/api/template/import")
async def import_template(file: UploadFile = File(...)) -> dict[str, Any]:
    try:
        raw = await file.read()
        payload = json.loads(raw.decode("utf-8"))
        updated = store.import_template(payload)
        return {"status": "imported", "title": updated.get("title_de") or updated.get("title"), "letters_count": len(updated.get("letters", []))}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Import fehlgeschlagen: {exc}") from exc


@app.post("/api/carousel")
async def build_carousel(filters: CarouselFilterRequest) -> dict[str, Any]:
    cards = store.build_carousel(filters)
    return {"count": len(cards), "cards": cards}


@app.post("/api/letters/{letter_id}/words")
async def add_word(letter_id: str, req: WordCreateRequest) -> dict[str, Any]:
    try:
        word = store.add_word(letter_id, req)
        return {"status": "created", "word": word}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/word-pairs")
async def add_word_pair(req: WordPairCreateRequest) -> dict[str, Any]:
    pair = store.add_word_pair(req)
    return {"status": "created", "pair": pair}


@app.post("/api/media/upload-image/{letter_id}/{word_id}")
async def upload_word_image(letter_id: str, word_id: str, file: UploadFile = File(...)) -> dict[str, Any]:
    letter, word = store.find_word(letter_id, word_id)
    if not letter or not word:
        raise HTTPException(status_code=404, detail="Buchstabe oder Wort nicht gefunden.")
    try:
        url = await save_uploaded_image(file, f"{letter_id}_{word_id}")
        updated = store.update_word_media(letter_id, word_id, image_url=url)
        return {"status": "uploaded", "image_url": url, "word": updated}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/media/upload-audio/{letter_id}/{word_id}")
async def upload_word_audio(
    letter_id: str,
    word_id: str,
    target: str = Form("word"),
    file: UploadFile = File(...),
) -> dict[str, Any]:
    letter, word = store.find_word(letter_id, word_id)
    if not letter or not word:
        raise HTTPException(status_code=404, detail="Buchstabe oder Wort nicht gefunden.")
    try:
        url = await save_uploaded_audio(file, f"{letter_id}_{word_id}_{target}")
        if target == "statement":
            updated = store.update_word_media(letter_id, word_id, statement_audio_url=url)
        else:
            updated = store.update_word_media(letter_id, word_id, audio_url=url)
        return {"status": "uploaded", "audio_url": url, "target": target, "word": updated}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/media/fetch-url/{letter_id}/{word_id}")
async def fetch_word_media_url(letter_id: str, word_id: str, req: MediaUrlFetchRequest) -> dict[str, Any]:
    letter, word = store.find_word(letter_id, word_id)
    if not letter or not word:
        raise HTTPException(status_code=404, detail="Buchstabe oder Wort nicht gefunden.")
    try:
        local_url = fetch_remote_media(req.url, req.media_type, f"{letter_id}_{word_id}_{req.media_type}")
        if req.media_type == "image":
            updated = store.update_word_media(letter_id, word_id, image_url=local_url)
        elif req.media_type == "statement_audio":
            updated = store.update_word_media(letter_id, word_id, statement_audio_url=local_url)
        else:
            updated = store.update_word_media(letter_id, word_id, audio_url=local_url)
        return {"status": "fetched", "local_url": local_url, "media_type": req.media_type, "word": updated}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Download fehlgeschlagen: {exc}") from exc


@app.post("/api/media/generate-tts/{letter_id}/{word_id}")
async def generate_word_tts(letter_id: str, word_id: str, req: TtsGenerateRequest) -> dict[str, Any]:
    letter, word = store.find_word(letter_id, word_id)
    if not letter or not word:
        raise HTTPException(status_code=404, detail="Buchstabe oder Wort nicht gefunden.")
    text = word["statement_ar"] if req.target == "statement" else word["ar"]
    result = generate_arabic_tts(text, f"{letter_id}_{word_id}_{req.target}", slow=req.slow)
    if result["generated"] and result["audio_url"]:
        if req.target == "statement":
            store.update_word_media(letter_id, word_id, statement_audio_url=result["audio_url"])
        else:
            store.update_word_media(letter_id, word_id, audio_url=result["audio_url"])
    return result


# =========================================================================
# System, Installer Info & Safe ZIP Update Endpoints
# =========================================================================

@app.get("/api/system/info")
async def system_info() -> dict[str, Any]:
    return {
        "version": get_version(),
        "python_version": sys.version.split()[0],
        "backups": list_backups(),
        "installer_scripts": ["install.py", "install.sh", "install.bat"],
        "cli_updater": "update_from_zip.py",
    }


@app.get("/api/system/backups")
async def system_backups() -> list[dict[str, Any]]:
    return list_backups()


@app.get("/api/system/export-zip")
async def system_export_zip() -> FileResponse:
    ver = get_version()
    prebuilt = ROOT / "dist" / f"bayan-arabic-v{ver}.zip"
    if prebuilt.exists():
        return FileResponse(
            path=str(prebuilt),
            filename=prebuilt.name,
            media_type="application/zip",
        )
    info = build_release_zip(notes="Bayan Release-Paket (Qt6 Offline-First + Installer & ZIP-Updater)")
    return FileResponse(
        path=info["path"],
        filename=info["filename"],
        media_type="application/zip",
    )


@app.get("/download", include_in_schema=False)
async def download_page():
    from fastapi.responses import HTMLResponse

    ver = get_version()
    zip_path = ROOT / "dist" / f"bayan-arabic-v{ver}.zip"
    if not zip_path.exists():
        build_release_zip(version=ver)
    size_mb = zip_path.stat().st_size / (1024 * 1024)
    html = f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Download · {zip_path.name}</title>
  <style>
    body {{
      margin: 0; font-family: system-ui, -apple-system, sans-serif;
      background: #F7F3EB; color: #1C1917;
      display: flex; align-items: center; justify-content: center;
      min-height: 100vh; padding: 1.5rem;
    }}
    .card {{
      max-width: 560px; width: 100%; background: #FFFDF9;
      border: 1px solid #E5DDD0; border-radius: 22px;
      padding: 2rem; box-shadow: 0 12px 32px rgba(28,25,23,0.08);
      text-align: center;
    }}
    .glyph {{
      display: inline-block; background: #B45309; color: #fff;
      font-size: 1.8rem; font-weight: 700; padding: 0.45rem 1rem;
      border-radius: 14px; margin-bottom: 1rem;
    }}
    h1 {{ margin: 0 0 0.4rem; font-size: 1.45rem; }}
    p {{ color: #57534E; line-height: 1.5; margin: 0 0 1.4rem; }}
    .dl-btn {{
      display: inline-block; background: #B45309; color: #fff;
      text-decoration: none; font-weight: 700; font-size: 1rem;
      padding: 0.9rem 1.8rem; border-radius: 14px;
      box-shadow: 0 8px 20px rgba(180,83,9,0.24);
    }}
    .dl-btn:hover {{ background: #92400E; }}
    .steps {{
      margin-top: 1.5rem; text-align: left; background: #F7F3EB;
      border: 1px solid #E5DDD0; border-radius: 14px; padding: 1rem 1.2rem;
      font-size: 0.88rem; color: #44403C;
    }}
    code {{ background: #EAE2D4; padding: 0.12rem 0.38rem; border-radius: 5px; }}
  </style>
</head>
<body>
  <div class="card">
    <div class="glyph" dir="rtl" lang="ar">بَيَان</div>
    <h1>{zip_path.name}</h1>
    <p>Version v{ver} · {size_mb:.1f} MB · 112 Dateien<br/>Python Qt6 Desktop-App (100 % Offline-First), Installer &amp; ZIP-Updater</p>
    <a class="dl-btn" href="/api/system/export-zip" download="{zip_path.name}">ZIP-Paket jetzt herunterladen ↓</a>
    <div class="steps">
      <strong>Nach dem Entpacken:</strong><br/>
      • <strong>Windows:</strong> Doppelklick auf <code>install.bat</code> → danach <code>start_bayan.bat</code><br/>
      • <strong>Linux / macOS:</strong> <code>./install.sh</code> → danach <code>./start_bayan.sh</code>
    </div>
  </div>
</body>
</html>"""
    return HTMLResponse(content=html)


@app.post("/api/system/update-zip")
async def system_update_zip(file: UploadFile = File(...)) -> dict[str, Any]:
    if not (file.filename or "").lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Bitte lade eine gültige .zip-Datei hoch.")
    try:
        raw = await file.read()
        result = apply_zip_update(raw)
        store.reload()
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"ZIP-Update fehlgeschlagen: {exc}") from exc


@app.post("/api/system/update-zip-url")
async def system_update_zip_url(req: ZipUrlUpdateRequest) -> dict[str, Any]:
    try:
        result = fetch_and_apply_zip_url(req.url)
        store.reload()
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"ZIP-Download/Update fehlgeschlagen: {exc}") from exc


@app.post("/api/system/rollback/{backup_name}")
async def system_rollback(backup_name: str) -> dict[str, Any]:
    try:
        result = rollback_to_backup(backup_name)
        store.reload()
        return result
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Wiederherstellung fehlgeschlagen: {exc}") from exc
