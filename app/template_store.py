"""Template persistence, learning progress store, and bilingual carousel deck builder."""

from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from app.models import (
    CarouselFilterRequest,
    ProgressUpdateRequest,
    WordCreateRequest,
    WordPairCreateRequest,
)

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "app" / "data"
DEFAULT_TEMPLATE_PATH = DATA_DIR / "arabic_level1_template.json"
LEVEL2_STORIES_PATH = DATA_DIR / "arabic_level2_stories.json"
LEVELB_NASREDDIN_PATH = DATA_DIR / "arabic_levelb_nasreddin.json"
LEVELC_IBNAQIL_PATH = DATA_DIR / "arabic_levelc_ibn_aqil.json"
LEVELC_EDITS_PATH = DATA_DIR / "levelc_custom_edits.json"
QURAN_STORIES_PATH = DATA_DIR / "arabic_quran_stories.json"
PROGRESS_PATH = DATA_DIR / "progress.json"
CUSTOM_TEMPLATES_DIR = DATA_DIR / "custom_templates"

POS_DE = {"initial": "Am Anfang", "medial": "In der Mitte", "final": "Am Ende"}
POS_AR = {"initial": "فِي البِدَايَة", "medial": "فِي الوَسَط", "final": "فِي النِّهَايَة"}


def slugify(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    if cleaned:
        return cleaned[:32]
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]


class TemplateStore:
    """Manages loading, updating, exporting, progress tracking, and querying learning templates."""

    def __init__(self, path: Path = DEFAULT_TEMPLATE_PATH) -> None:
        self.path = path
        CUSTOM_TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)
        self._data: dict[str, Any] = self._load_from_disk()
        self._level2: dict[str, Any] = self._load_level2_from_disk()
        self._levelb: dict[str, Any] = self._load_levelb_from_disk()
        self._levelc_edits: dict[str, Any] = self._load_levelc_edits_from_disk()
        self._levelc: dict[str, Any] = self._load_levelc_from_disk()
        self._quran_stories: dict[str, Any] = self._load_quran_stories_from_disk()
        self._progress: dict[str, Any] = self._load_progress()

    def _load_from_disk(self) -> dict[str, Any]:
        if not self.path.exists():
            raise FileNotFoundError(f"Template file not found: {self.path}")
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _load_level2_from_disk(self) -> dict[str, Any]:
        if LEVEL2_STORIES_PATH.exists():
            try:
                return json.loads(LEVEL2_STORIES_PATH.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"id": "arabic-level-2-comics-100", "version": "9.0.0", "themes": [], "stories": []}

    def _load_levelb_from_disk(self) -> dict[str, Any]:
        if LEVELB_NASREDDIN_PATH.exists():
            try:
                return json.loads(LEVELB_NASREDDIN_PATH.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"id": "arabic-level-b-nasreddin-30", "version": "9.0.0", "units": [], "anecdotes": []}

    def _load_levelc_edits_from_disk(self) -> dict[str, Any]:
        if LEVELC_EDITS_PATH.exists():
            try:
                data = json.loads(LEVELC_EDITS_PATH.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    return data
            except Exception:
                pass
        return {}

    def _apply_levelc_edits(self, data: dict[str, Any]) -> dict[str, Any]:
        """Overlay user's live edits onto base Sharḥ Ibn ʿAqīl dataset non-destructively."""
        if not self._levelc_edits:
            return data
        for ch in data.get("chapters", []):
            ed = self._levelc_edits.get(ch.get("id"))
            if not isinstance(ed, dict):
                continue
            # Verse translations & transliterations
            v_edits = ed.get("verses") or {}
            for idx_str, v_patch in v_edits.items():
                try:
                    v_idx = int(idx_str)
                except ValueError:
                    continue
                if 0 <= v_idx < len(ch.get("verses", [])) and isinstance(v_patch, dict):
                    if "de" in v_patch:
                        ch["verses"][v_idx]["de"] = str(v_patch["de"])
                    if "latin" in v_patch:
                        ch["verses"][v_idx]["latin"] = str(v_patch["latin"])
            # Sharḥ interpretation fields
            sh_patch = ed.get("sharh") or {}
            if isinstance(sh_patch, dict):
                sh = ch.setdefault("sharh", {})
                for key in (
                    "summary_de",
                    "summary_ar",
                    "key_rule_de",
                    "key_rule_ar",
                    "deep_logic_de",
                    "pitfall_de",
                    "reading_tip_de",
                ):
                    if key in sh_patch:
                        sh[key] = str(sh_patch[key])
                vc_list = sh_patch.get("verse_commentaries_de")
                if isinstance(vc_list, list):
                    for i, txt in enumerate(vc_list):
                        if i < len(sh.get("verse_commentary", [])):
                            sh["verse_commentary"][i]["explain_de"] = str(txt)
                # Keep Mindmap rule node synced with live edited key rule
                mm = ch.get("mindmap") or {}
                for br in mm.get("branches", []):
                    if br.get("id") == "rules" and br.get("nodes"):
                        if "key_rule_de" in sh_patch:
                            br["nodes"][0]["detail_de"] = str(sh_patch["key_rule_de"])
                        if "key_rule_ar" in sh_patch:
                            br["nodes"][0]["detail_ar"] = str(sh_patch["key_rule_ar"])
        return data

    def _load_levelc_from_disk(self) -> dict[str, Any]:
        if LEVELC_IBNAQIL_PATH.exists():
            try:
                raw = json.loads(LEVELC_IBNAQIL_PATH.read_text(encoding="utf-8"))
                return self._apply_levelc_edits(raw)
            except Exception:
                pass
        return {"id": "arabic-level-c-ibn-aqil-alfiyya-68", "version": "9.0.0", "parts": [], "chapters": []}

    def save_levelc_edits(
        self,
        chapter_id: str,
        *,
        verse_index: int | None = None,
        verse_de: str | None = None,
        verse_latin: str | None = None,
        sharh_patch: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Persist live edits to Alfiyya translations and Ibn ʿAqīl Sharḥ commentary."""
        entry = self._levelc_edits.setdefault(chapter_id, {})
        if verse_index is not None:
            v_map = entry.setdefault("verses", {})
            vp = v_map.setdefault(str(verse_index), {})
            if verse_de is not None:
                vp["de"] = verse_de.strip()
            if verse_latin is not None:
                vp["latin"] = verse_latin.strip()
        if sharh_patch:
            s_map = entry.setdefault("sharh", {})
            for k, val in sharh_patch.items():
                if val is not None:
                    s_map[k] = val
        LEVELC_EDITS_PATH.write_text(
            json.dumps(self._levelc_edits, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self._levelc = self._load_levelc_from_disk()
        return next((c for c in self._levelc.get("chapters", []) if c["id"] == chapter_id), {})

    def reset_levelc_chapter_edits(self, chapter_id: str) -> dict[str, Any]:
        """Restore original scholarly translations & Ibn ʿAqīl commentary for a chapter."""
        if chapter_id in self._levelc_edits:
            del self._levelc_edits[chapter_id]
            if self._levelc_edits:
                LEVELC_EDITS_PATH.write_text(
                    json.dumps(self._levelc_edits, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
            elif LEVELC_EDITS_PATH.exists():
                LEVELC_EDITS_PATH.unlink(missing_ok=True)
        self._levelc = self._load_levelc_from_disk()
        return next((c for c in self._levelc.get("chapters", []) if c["id"] == chapter_id), {})

    def has_levelc_custom_edits(self, chapter_id: str) -> bool:
        return chapter_id in self._levelc_edits

    def _load_quran_stories_from_disk(self) -> dict[str, Any]:
        if QURAN_STORIES_PATH.exists():
            try:
                return json.loads(QURAN_STORIES_PATH.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"id": "arabic-quran-stories-comics-25", "version": "11.0.0", "stories": []}

    def reload(self) -> None:
        self._data = self._load_from_disk()
        self._level2 = self._load_level2_from_disk()
        self._levelb = self._load_levelb_from_disk()
        self._levelc_edits = self._load_levelc_edits_from_disk()
        self._levelc = self._load_levelc_from_disk()
        self._quran_stories = self._load_quran_stories_from_disk()
        self._progress = self._load_progress()

    def _load_progress(self) -> dict[str, Any]:
        if PROGRESS_PATH.exists():
            try:
                data = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
                data.setdefault("completed_stories", [])
                data.setdefault("completed_nasreddin", [])
                data.setdefault("completed_ibnaqil", [])
                data.setdefault("trained_alfiyya_verses", [])
                data.setdefault("completed_quran_stories", [])
                return data
            except Exception:
                pass
        return {
            "mastered_letters": [],
            "mastered_words": [],
            "completed_stories": [],
            "completed_nasreddin": [],
            "completed_ibnaqil": [],
            "trained_alfiyya_verses": [],
            "completed_quran_stories": [],
            "quiz_correct": 0,
            "quiz_total": 0,
        }

    def get_progress(self) -> dict[str, Any]:
        self._progress.setdefault("completed_stories", [])
        self._progress.setdefault("completed_nasreddin", [])
        self._progress.setdefault("completed_ibnaqil", [])
        self._progress.setdefault("trained_alfiyya_verses", [])
        self._progress.setdefault("completed_quran_stories", [])
        return self._progress

    def save_progress(self, req: ProgressUpdateRequest) -> dict[str, Any]:
        stories = (
            sorted(set(req.completed_stories))
            if req.completed_stories is not None
            else sorted(set(self._progress.get("completed_stories", [])))
        )
        nasreddin = (
            sorted(set(req.completed_nasreddin))
            if req.completed_nasreddin is not None
            else sorted(set(self._progress.get("completed_nasreddin", [])))
        )
        ibnaqil = (
            sorted(set(req.completed_ibnaqil))
            if req.completed_ibnaqil is not None
            else sorted(set(self._progress.get("completed_ibnaqil", [])))
        )
        verses = (
            sorted(set(req.trained_alfiyya_verses))
            if req.trained_alfiyya_verses is not None
            else sorted(set(self._progress.get("trained_alfiyya_verses", [])))
        )
        quran = (
            sorted(set(req.completed_quran_stories))
            if req.completed_quran_stories is not None
            else sorted(set(self._progress.get("completed_quran_stories", [])))
        )
        self._progress = {
            "mastered_letters": sorted(set(req.mastered_letters)),
            "mastered_words": sorted(set(req.mastered_words)),
            "completed_stories": stories,
            "completed_nasreddin": nasreddin,
            "completed_ibnaqil": ibnaqil,
            "trained_alfiyya_verses": verses,
            "completed_quran_stories": quran,
            "quiz_correct": max(0, req.quiz_correct),
            "quiz_total": max(0, req.quiz_total),
        }
        PROGRESS_PATH.write_text(
            json.dumps(self._progress, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return self._progress

    def save(self) -> None:
        self.path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def get_template(self) -> dict[str, Any]:
        return self._data

    def get_level2_stories(self) -> dict[str, Any]:
        return self._level2

    def get_levelb_nasreddin(self) -> dict[str, Any]:
        return self._levelb

    def get_levelc_ibnaqil(self) -> dict[str, Any]:
        return self._levelc

    def get_quran_stories(self) -> dict[str, Any]:
        return self._quran_stories

    def list_templates(self) -> list[dict[str, str]]:
        templates = [
            {
                "id": self._data.get("id", "arabic-level-1-bilingual-v2"),
                "title": self._data.get("title_de", "Bayan · Arabisch lernen"),
                "file": self.path.name,
                "active": "true",
            }
        ]
        for file in sorted(CUSTOM_TEMPLATES_DIR.glob("*.json")):
            try:
                content = json.loads(file.read_text(encoding="utf-8"))
                templates.append(
                    {
                        "id": content.get("id", file.stem),
                        "title": content.get("title_de") or content.get("title") or file.stem,
                        "file": file.name,
                        "active": "false",
                    }
                )
            except Exception:
                continue
        return templates

    def import_template(self, payload: dict[str, Any]) -> dict[str, Any]:
        if "letters" not in payload or not isinstance(payload["letters"], list):
            raise ValueError("Template JSON muss ein 'letters'-Array enthalten.")
        backup_name = f"backup_{slugify(self._data.get('id', 'template'))}.json"
        (CUSTOM_TEMPLATES_DIR / backup_name).write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self._data = payload
        self.save()
        return self._data

    def find_letter(self, letter_id: str) -> dict[str, Any] | None:
        for letter in self._data.get("letters", []):
            if letter["id"] == letter_id:
                return letter
        return None

    def find_word(self, letter_id: str, word_id: str) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
        letter = self.find_letter(letter_id)
        if not letter:
            return None, None
        for word in letter.get("words", []):
            if word["id"] == word_id:
                return letter, word
        return letter, None

    def add_word(self, letter_id: str, req: WordCreateRequest) -> dict[str, Any]:
        letter = self.find_letter(letter_id)
        if not letter:
            raise KeyError(f"Buchstabe '{letter_id}' nicht gefunden.")

        base_id = f"{letter_id}_{slugify(req.latin or req.ar)}"
        existing_ids = {w["id"] for w in letter.get("words", [])}
        word_id = base_id
        counter = 2
        while word_id in existing_ids:
            word_id = f"{base_id}_{counter}"
            counter += 1

        new_word = {
            "id": word_id,
            "letter_id": letter_id,
            "target_letter": letter["letter"],
            "position": req.position,
            "position_label_de": POS_DE[req.position],
            "position_label_ar": POS_AR[req.position],
            "vowel_type": req.vowel_type,
            "ar": req.ar.strip(),
            "ar_plain": (req.ar_plain or req.ar).strip(),
            "syllables": (req.syllables or req.ar).strip(),
            "latin": req.latin.strip(),
            "de": (req.de or req.hint_ar).strip(),
            "hint_ar": (req.hint_ar or req.de).strip(),
            "statement_ar": req.statement_ar.strip(),
            "statement_latin": req.statement_latin.strip(),
            "statement_de": req.statement_de.strip(),
            "image_url": req.image_url.strip() or "/static/media/images/kitab.jpg",
            "image_kind": "custom" if req.image_url.strip() else "watercolor",
            "audio_url": "",
            "statement_audio_url": "",
        }
        letter.setdefault("words", []).append(new_word)
        self.save()
        return new_word

    def update_word_media(
        self,
        letter_id: str,
        word_id: str,
        *,
        image_url: str | None = None,
        audio_url: str | None = None,
        statement_audio_url: str | None = None,
    ) -> dict[str, Any]:
        _, word = self.find_word(letter_id, word_id)
        if not word:
            raise KeyError(f"Wort '{word_id}' nicht gefunden.")
        if image_url is not None:
            word["image_url"] = image_url
            word["image_kind"] = "custom"
        if audio_url is not None:
            word["audio_url"] = audio_url
        if statement_audio_url is not None:
            word["statement_audio_url"] = statement_audio_url
        self.save()
        return word

    def add_word_pair(self, req: WordPairCreateRequest) -> dict[str, Any]:
        pair_id = f"pair_{slugify(req.a.latin or req.a.ar)}_{slugify(req.b.latin or req.b.ar)}"
        new_pair = {
            "id": pair_id,
            "category": req.category,
            "category_label_de": "Kurzvokal ↔ Langvokal" if req.category == "vokal" else "Artikulations-Minimalpaar",
            "category_label_ar": "حَرَكَة قَصِيرَة ↔ مَدّ طَوِيل" if req.category == "vokal" else "ثُنَائِيَّات المَخَارِج",
            "letters": req.letters,
            "focus_de": req.focus_de.strip(),
            "focus_ar": req.focus_ar.strip(),
            "tip_de": req.tip_de.strip(),
            "tip_ar": req.tip_ar.strip(),
            "a": req.a.model_dump(),
            "b": req.b.model_dump(),
        }
        self._data.setdefault("word_pairs", []).append(new_pair)
        self.save()
        return new_pair

    def build_carousel(self, filters: CarouselFilterRequest) -> list[dict[str, Any]]:
        cards: list[dict[str, Any]] = []

        if filters.pair_ids:
            pair_set = set(filters.pair_ids)
            for pair in self._data.get("word_pairs", []):
                if pair["id"] in pair_set:
                    for side_key, label_de, label_ar in (("a", "Paar A", "الكلمة ١"), ("b", "Paar B", "الكلمة ٢")):
                        side = pair[side_key]
                        cards.append(
                            {
                                "card_type": "pair",
                                "pair_id": pair["id"],
                                "id": f"{pair['id']}_{side_key}",
                                "letter_id": "pair",
                                "target_letter": " / ".join(pair.get("letters", [])[:2]) or side["ar"][0],
                                "letter_name_de": pair["category_label_de"],
                                "letter_name_ar": pair["category_label_ar"],
                                "position": "initial",
                                "position_label_de": f"{label_de} · {'Kurzvokal' if side['vowel'] == 'kurz' else 'Langvokal'}",
                                "position_label_ar": f"{label_ar} · {'حركة قصيرة' if side['vowel'] == 'kurz' else 'مدّ طويل'}",
                                "vowel_type": side["vowel"],
                                "ar": side["ar"],
                                "ar_plain": side["ar"],
                                "syllables": side["ar"],
                                "latin": side.get("latin", ""),
                                "de": side.get("de", ""),
                                "hint_ar": side.get("hint_ar", ""),
                                "statement_ar": side.get("statement_ar") or side["ar"],
                                "statement_latin": "",
                                "statement_de": side.get("statement_de", ""),
                                "image_url": "/static/media/images/qalam.jpg" if side_key == "a" else "/static/media/images/kitab.jpg",
                                "audio_url": "",
                                "statement_audio_url": "",
                                "articulation_point_de": pair["focus_de"],
                                "articulation_point_ar": pair["focus_ar"],
                                "how_to_de": pair["tip_de"],
                                "how_to_ar": pair["tip_ar"],
                            }
                        )

        include_letters = (
            bool(filters.letter_ids)
            or bool(filters.zones)
            or bool(filters.positions)
            or bool(filters.vowel_types)
            or not filters.pair_ids
        )
        if include_letters:
            letter_set = set(filters.letter_ids)
            zone_set = set(filters.zones)
            pos_set = set(filters.positions)
            vowel_set = set(filters.vowel_types)

            pos_rank = {"initial": 0, "medial": 1, "final": 2}
            for letter in self._data.get("letters", []):
                if letter_set and letter["id"] not in letter_set:
                    continue
                if zone_set and letter["zone"] not in zone_set:
                    continue
                ordered_words = sorted(
                    letter.get("words", []),
                    key=lambda w: (0 if w.get("vowel_type") == "kurz" else 1, pos_rank.get(w.get("position", ""), 9)),
                )
                for word in ordered_words:
                    if pos_set and word["position"] not in pos_set:
                        continue
                    if vowel_set and word["vowel_type"] not in vowel_set:
                        continue
                    if filters.only_illustrated and word.get("image_kind") not in ("watercolor", "photo"):
                        continue
                    card = copy.deepcopy(word)
                    card["card_type"] = "word"
                    card["letter_name_de"] = letter["name_de"]
                    card["letter_name_ar"] = letter["name_ar"]
                    card["ipa"] = letter.get("ipa", "")
                    card["zone"] = letter["zone"]
                    card["forms"] = letter["forms"]
                    card["letter_vowels"] = letter.get("vowels", {})
                    card["articulation_point_de"] = letter["articulation"]["point_de"]
                    card["articulation_point_ar"] = letter["articulation"]["point_ar"]
                    card["how_to_de"] = letter["articulation"]["how_to_de"]
                    card["how_to_ar"] = letter["articulation"]["how_to_ar"]
                    cards.append(card)

        return cards
