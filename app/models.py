"""Pydantic models for Bayan – Bilingual Arabic Learning Program & Template System."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class WordCreateRequest(BaseModel):
    position: Literal["initial", "medial", "final"] = "initial"
    vowel_type: Literal["kurz", "lang"] = "kurz"
    ar: str = Field(..., min_length=1)
    ar_plain: str = ""
    syllables: str = ""
    latin: str = ""
    de: str = ""
    hint_ar: str = ""
    statement_ar: str = Field(..., min_length=1)
    statement_latin: str = ""
    statement_de: str = ""
    image_url: str = ""


class WordPairItem(BaseModel):
    ar: str = Field(..., min_length=1)
    latin: str = ""
    de: str = ""
    hint_ar: str = ""
    vowel: Literal["kurz", "lang"] = "kurz"
    statement_ar: str = ""
    statement_de: str = ""


class WordPairCreateRequest(BaseModel):
    category: Literal["vokal", "artikulation"] = "vokal"
    letters: list[str] = Field(default_factory=list)
    focus_de: str = ""
    focus_ar: str = ""
    tip_de: str = ""
    tip_ar: str = ""
    a: WordPairItem
    b: WordPairItem


class MediaUrlFetchRequest(BaseModel):
    url: str = Field(..., min_length=8)
    media_type: Literal["image", "audio", "statement_audio"] = "image"


class TtsGenerateRequest(BaseModel):
    target: Literal["word", "statement"] = "word"
    slow: bool = False


class CarouselFilterRequest(BaseModel):
    letter_ids: list[str] = Field(default_factory=list)
    zones: list[str] = Field(default_factory=list)
    positions: list[Literal["initial", "medial", "final"]] = Field(default_factory=list)
    vowel_types: list[Literal["kurz", "lang"]] = Field(default_factory=list)
    pair_ids: list[str] = Field(default_factory=list)
    only_illustrated: bool = False


class ProgressUpdateRequest(BaseModel):
    mastered_letters: list[str] = Field(default_factory=list)
    mastered_words: list[str] = Field(default_factory=list)
    completed_stories: list[str] | None = None
    completed_nasreddin: list[str] | None = None
    completed_ibnaqil: list[str] | None = None
    trained_alfiyya_verses: list[str] | None = None
    completed_quran_stories: list[str] | None = None
    quiz_correct: int = 0
    quiz_total: int = 0


class LevelCEditRequest(BaseModel):
    chapter_id: str = Field(..., min_length=1)
    verse_index: int | None = None
    verse_de: str | None = None
    verse_latin: str | None = None
    summary_de: str | None = None
    summary_ar: str | None = None
    key_rule_de: str | None = None
    key_rule_ar: str | None = None
    deep_logic_de: str | None = None
    pitfall_de: str | None = None
    reading_tip_de: str | None = None
    verse_commentaries_de: list[str] | None = None


class ZipUrlUpdateRequest(BaseModel):
    url: str = Field(..., min_length=8)

