"""Media service for uploading, downloading, and generating pronunciation audio & images (Arabic messages)."""

from __future__ import annotations

import hashlib
import mimetypes
import re
import urllib.parse
import urllib.request
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from fastapi import UploadFile

ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = ROOT / "static" / "media" / "images"
AUDIO_DIR = ROOT / "static" / "media" / "audio"

ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".svg", ".gif"}
ALLOWED_AUDIO_EXTS = {".mp3", ".wav", ".ogg", ".webm", ".m4a"}
MAX_DOWNLOAD_BYTES = 10 * 1024 * 1024


def ensure_dirs() -> None:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)


def safe_stem(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", name).strip("_")
    return cleaned[:48] or "asset"


def detect_tts_capabilities() -> dict[str, Any]:
    has_gtts = False
    try:
        import gtts  # noqa: F401
        has_gtts = True
    except ImportError:
        pass
    return {
        "python_gtts_available": has_gtts,
        "browser_web_speech_supported": True,
        "custom_upload_and_recording": True,
    }


async def save_uploaded_image(file: UploadFile, prefix: str) -> str:
    ensure_dirs()
    orig_name = file.filename or "upload.png"
    ext = Path(orig_name).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTS:
        guessed = mimetypes.guess_extension(file.content_type or "") or ""
        ext = ".jpg" if guessed == ".jpe" else guessed
    if ext not in ALLOWED_IMAGE_EXTS:
        raise ValueError(f"صيغة الصورة '{ext}' غير مدعومة. الصيغ المسموحة: JPG, PNG, WebP, SVG.")

    content = await file.read()
    if len(content) > MAX_DOWNLOAD_BYTES:
        raise ValueError("حجم الصورة يتجاوز الحدّ الأقصى (10 ميجابايت).")
    digest = hashlib.sha1(content).hexdigest()[:8]
    filename = f"{safe_stem(prefix)}_{digest}{ext}"
    (IMAGES_DIR / filename).write_bytes(content)
    return f"/static/media/images/{filename}"


async def save_uploaded_audio(file: UploadFile, prefix: str) -> str:
    ensure_dirs()
    orig_name = file.filename or "audio.webm"
    ext = Path(orig_name).suffix.lower()
    if ext not in ALLOWED_AUDIO_EXTS:
        ctype = (file.content_type or "").split(";")[0].strip().lower()
        mapping = {
            "audio/mpeg": ".mp3",
            "audio/mp3": ".mp3",
            "audio/wav": ".wav",
            "audio/x-wav": ".wav",
            "audio/ogg": ".ogg",
            "audio/webm": ".webm",
            "audio/mp4": ".m4a",
        }
        ext = mapping.get(ctype, ".webm")
    if ext not in ALLOWED_AUDIO_EXTS:
        raise ValueError(f"صيغة الصوت '{ext}' غير مدعومة. الصيغ المسموحة: MP3, WAV, OGG, WebM, M4A.")

    content = await file.read()
    if len(content) > MAX_DOWNLOAD_BYTES:
        raise ValueError("حجم الملف الصوتي يتجاوز 10 ميجابايت.")
    digest = hashlib.sha1(content).hexdigest()[:8]
    filename = f"{safe_stem(prefix)}_{digest}{ext}"
    (AUDIO_DIR / filename).write_bytes(content)
    return f"/static/media/audio/{filename}"


def fetch_remote_media(url: str, media_type: str, prefix: str) -> str:
    ensure_dirs()
    parsed = urllib.parse.urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("يُسمح فقط بروابط http:// أو https://.")

    req = urllib.request.Request(url.strip(), headers={"User-Agent": "Bayan-Arabic-Template/1.1"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        ctype = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        data = resp.read(MAX_DOWNLOAD_BYTES + 1)
        if len(data) > MAX_DOWNLOAD_BYTES:
            raise ValueError("حجم الملف المُنزَّل يتجاوز 10 ميجابايت.")

    url_ext = Path(parsed.path).suffix.lower()
    digest = hashlib.sha1(data).hexdigest()[:8]

    if media_type == "image":
        ext = url_ext if url_ext in ALLOWED_IMAGE_EXTS else (mimetypes.guess_extension(ctype) or ".jpg")
        ext = ".jpg" if ext == ".jpe" else ext
        if ext not in ALLOWED_IMAGE_EXTS:
            raise ValueError(f"الرابط لا يشير إلى صورة مدعومة ({ctype or ext}).")
        filename = f"{safe_stem(prefix)}_{digest}{ext}"
        (IMAGES_DIR / filename).write_bytes(data)
        return f"/static/media/images/{filename}"

    ext = url_ext if url_ext in ALLOWED_AUDIO_EXTS else (mimetypes.guess_extension(ctype) or ".mp3")
    if ext not in ALLOWED_AUDIO_EXTS:
        ext = ".mp3"
    filename = f"{safe_stem(prefix)}_{digest}{ext}"
    (AUDIO_DIR / filename).write_bytes(data)
    return f"/static/media/audio/{filename}"


def generate_arabic_tts(text: str, prefix: str, slow: bool = False) -> dict[str, Any]:
    ensure_dirs()
    try:
        from gtts import gTTS  # type: ignore

        digest = hashlib.sha1(f"{text}_{slow}".encode("utf-8")).hexdigest()[:8]
        filename = f"tts_{safe_stem(prefix)}_{digest}.mp3"
        out_path = AUDIO_DIR / filename
        tts = gTTS(text=text, lang="ar", slow=slow)
        tts.save(str(out_path))
        return {
            "generated": True,
            "engine": "gtts",
            "audio_url": f"/static/media/audio/{filename}",
            "message": "تمّ توليد النطق العربي وحفظه بصيغة MP3 بنجاح.",
        }
    except ImportError:
        return {
            "generated": False,
            "engine": "browser_web_speech",
            "audio_url": "",
            "message": "مكتبة gTTS غير مثبّتة على الخادم — يعمل النطق العربي المباشر تلقائياً، أو يمكنك تسجيل صوتك ورفعه مباشرةً.",
        }
    except Exception as exc:
        return {
            "generated": False,
            "engine": "browser_web_speech",
            "audio_url": "",
            "message": f"تعذّر الاتصال بخدمة التوليد ({exc}). يعمل النطق العربي المباشر أو التسجيل اليدوي.",
        }
