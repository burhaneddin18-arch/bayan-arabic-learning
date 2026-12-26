"""Persistent local user settings for Bayan (voice engine, Hugging Face model/token, theme, speed)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SETTINGS_PATH = ROOT / "app" / "data" / "settings.json"

DEFAULT_SETTINGS: dict[str, Any] = {
    "voice_engine": "auto",  # auto | hf_local | hf_api | espeak | system | edge_tts | gtts
    "hf_model": "facebook/mms-tts-ara",
    "hf_token": "",
    "speech_rate": 1.0,
    "volume": 0.95,
    "theme": "warm",  # warm | dark | oasis
    "lang": "de",  # de | ar
    "network_enabled": False,
    "auto_play_comic": True,
}

HF_MODEL_PRESETS: list[tuple[str, str]] = [
    ("facebook/mms-tts-ara", "Meta MMS Arabisch (Standard · Klein & klar, lokal & API)"),
    ("facebook/mms-tts-arb", "Meta MMS Hocharabisch / Fusha (MSA)"),
    ("MBZUAI/speecht5_tts_clartts_ar", "MBZUAI ClarTTS Arabisch (HF API)"),
]


def load_settings() -> dict[str, Any]:
    data = dict(DEFAULT_SETTINGS)
    if SETTINGS_PATH.exists():
        try:
            raw = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                data.update(raw)
        except Exception:
            pass
    return data


def save_settings(updates: dict[str, Any]) -> dict[str, Any]:
    data = load_settings()
    data.update(updates)
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data
