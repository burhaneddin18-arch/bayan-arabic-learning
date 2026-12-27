"""
Matching Real Internet Image Fetcher (Wikipedia & Wikimedia Commons) for Bayan v10.0.0.

Fetches crisp, topic-matched, license-safe photographs from Wikipedia / Wikimedia Commons,
normalizes them to clean 800x560 JPEGs, and caches them locally in static/media/images/.
"""

from __future__ import annotations

import io
import json
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Iterable

try:
    from PIL import Image, ImageOps
except ImportError:  # Optional: falls back to saving raw downloaded image bytes
    Image = None  # type: ignore[assignment]
    ImageOps = None  # type: ignore[assignment]

USER_AGENT = (
    "BayanArabicLearning/10.0 "
    "(Educational Arabic Learning Desktop App; https://github.com/burhaneddin18-arch/bayan-arabic-learning)"
)

BAD_NAME_TOKENS = (
    ".svg",
    "flag_of",
    "coat_of_arms",
    "logo",
    "icon",
    "diagram",
    "map",
    "chart",
    "seal_of",
    "emblem",
    "symbol",
    "wiki",
    "locator",
    "blank",
    "signature",
    "question_book",
    "disambig",
)


def _http_get_json(url: str, timeout: float = 12.0) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_get_bytes(url: str, timeout: float = 15.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _is_good_photo_url(url: str) -> bool:
    low = (url or "").lower()
    if not low.startswith("http"):
        return False
    path = urllib.parse.urlsplit(low).path
    fname = path.rsplit("/", 1)[-1]
    if any(tok in fname for tok in BAD_NAME_TOKENS):
        return False
    return any(fname.endswith(ext) for ext in (".jpg", ".jpeg", ".webp", ".png"))


def _wikipedia_pageimage(title: str, lang: str = "en", thumb_size: int = 900) -> str | None:
    """Query Wikipedia's curated primary photo (pageimage) for an article title."""
    qs = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "redirects": "1",
            "prop": "pageimages",
            "piprop": "thumbnail",
            "pithumbsize": str(thumb_size),
            "titles": title,
        }
    )
    url = f"https://{lang}.wikipedia.org/w/api.php?{qs}"
    try:
        data = _http_get_json(url)
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            src = (page.get("thumbnail") or {}).get("source", "")
            if _is_good_photo_url(src):
                return src
    except Exception:
        return None
    return None


def _commons_search_photo(query: str, thumb_size: int = 900) -> str | None:
    """Fallback: search Wikimedia Commons directly for bitmap photographs."""
    qs = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrlimit": "8",
            "gsrsearch": f"{query} filetype:bitmap",
            "prop": "imageinfo",
            "iiprop": "url|mime|size",
            "iiurlwidth": str(thumb_size),
        }
    )
    url = f"https://commons.wikimedia.org/w/api.php?{qs}"
    try:
        data = _http_get_json(url)
        pages = list(data.get("query", {}).get("pages", {}).values())
        pages.sort(key=lambda p: p.get("index", 999))
        for page in pages:
            infos = page.get("imageinfo") or []
            if not infos:
                continue
            info = infos[0]
            mime = str(info.get("mime", "")).lower()
            if mime not in ("image/jpeg", "image/webp", "image/png"):
                continue
            w = int(info.get("width", 0) or 0)
            h = int(info.get("height", 0) or 0)
            if w < 300 or h < 220:
                continue
            src = info.get("thumburl") or info.get("url") or ""
            if _is_good_photo_url(src):
                return src
    except Exception:
        return None
    return None


def fetch_matching_photo_to_file(
    dest_path: Path,
    *,
    wiki_titles: Iterable[str] = (),
    commons_queries: Iterable[str] = (),
    wiki_lang: str = "en",
    target_size: tuple[int, int] = (800, 560),
) -> dict[str, str] | None:
    """Download a matching photo, crop/resize cleanly to JPEG, and save to dest_path."""
    candidate_urls: list[str] = []
    for title in wiki_titles:
        if not title:
            continue
        u = _wikipedia_pageimage(title, lang=wiki_lang)
        if u:
            candidate_urls.append(u)
            break
    if not candidate_urls:
        for q in commons_queries:
            if not q:
                continue
            u = _commons_search_photo(q)
            if u:
                candidate_urls.append(u)
                break
    # If primary wiki title failed, try remaining wiki titles
    if not candidate_urls:
        for title in list(wiki_titles)[1:]:
            u = _wikipedia_pageimage(title, lang=wiki_lang)
            if u:
                candidate_urls.append(u)
                break

    for img_url in candidate_urls:
        try:
            raw = _http_get_bytes(img_url)
            if len(raw) < 4000:
                continue
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            if Image is not None and ImageOps is not None:
                with Image.open(io.BytesIO(raw)) as im:
                    im = ImageOps.exif_transpose(im)
                    if im.mode in ("RGBA", "LA", "P"):
                        bg = Image.new("RGB", im.size, (248, 246, 242))
                        if im.mode == "P":
                            im = im.convert("RGBA")
                        bg.paste(im, mask=im.split()[-1] if im.mode in ("RGBA", "LA") else None)
                        im = bg
                    elif im.mode != "RGB":
                        im = im.convert("RGB")
                    fitted = ImageOps.fit(im, target_size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))
                    fitted.save(dest_path, format="JPEG", quality=84, optimize=True)
            else:
                dest_path.write_bytes(raw)
            return {"path": str(dest_path), "source_url": img_url}
        except Exception:
            continue
    return None


def fetch_photo_for_word_label(de_label: str, dest_path: Path) -> dict[str, str] | None:
    """Convenience runtime helper: fetch a matching internet photo for any German/English word label."""
    clean = (de_label or "").split("/")[0].split("(")[0].strip()
    if not clean:
        return None
    # Try German Wikipedia first (since labels are German), then English Commons search
    res = fetch_matching_photo_to_file(
        dest_path,
        wiki_titles=[clean],
        commons_queries=[clean],
        wiki_lang="de",
    )
    if res:
        return res
    return fetch_matching_photo_to_file(
        dest_path,
        wiki_titles=[clean],
        commons_queries=[clean],
        wiki_lang="en",
    )
