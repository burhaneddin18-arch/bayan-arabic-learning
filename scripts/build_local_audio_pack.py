#!/usr/bin/env python3
"""
Pre-generates a compact 100% local bundled Arabic MP3 audio pack inside
static/media/audio/bundled/ covering EVERY Arabic letter, vowel, word,
statement, Level-2 comic dialogue/proverb, and Level-B Mullah Nasreddin
anecdote & grammar example.

Result: Zero internet, zero downloads, and zero espeak-ng installation
required on Windows, macOS, or Linux — PySide6 plays every MP3 natively!
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "app" / "data"
OUT_DIR = ROOT / "static" / "media" / "audio" / "bundled"


def bundled_audio_key(text: str) -> str:
    norm = " ".join((text or "").strip().split())
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:12]


def collect_all_arabic_texts() -> list[str]:
    texts: set[str] = {
        "السَّلَامُ عَلَيْكُمْ! مَرْحَبًا بِكَ فِي بَيَان.",
        "السَّلَامُ عَلَيْكُمْ! أَهْلًا بِكَ فِي بَيَان.",
        "السَّلَامُ عَلَيْكُمْ",
    }

    # 1. Level 1 Template (letters, vowels, words, statements, pairs)
    l1_path = DATA_DIR / "arabic_level1_template.json"
    if l1_path.exists():
        l1 = json.loads(l1_path.read_text(encoding="utf-8"))
        for letter in l1.get("letters", []):
            for k in ("letter", "name_ar", "sound_sample_ar"):
                if letter.get(k):
                    texts.add(str(letter[k]))
            for v in letter.get("short_vowels", []) + letter.get("long_vowels", []):
                if v.get("ar"):
                    texts.add(str(v["ar"]))
                if v.get("glyph"):
                    texts.add(str(v["glyph"]))
            for w in letter.get("words", []):
                for k in ("ar", "statement_ar"):
                    if w.get(k):
                        texts.add(str(w[k]))
        for pair in l1.get("word_pairs", []):
            for side in ("a", "b"):
                item = pair.get(side) or {}
                for k in ("ar", "statement_ar"):
                    if item.get(k):
                        texts.add(str(item[k]))

    # 2. Level 2 (100 Comic Stories, words, dialogues, proverbs, cloze completed sentences)
    l2_path = DATA_DIR / "arabic_level2_stories.json"
    if l2_path.exists():
        l2 = json.loads(l2_path.read_text(encoding="utf-8"))
        for s in l2.get("stories", []):
            if s.get("title_ar"):
                texts.add(str(s["title_ar"]))
            prov = s.get("proverb") or {}
            if prov.get("ar"):
                texts.add(str(prov["ar"]))
            for w in s.get("level1_words", []) + s.get("modern_words", []):
                if w.get("ar"):
                    texts.add(str(w["ar"]))
            for sent in s.get("sentences", []) + s.get("core_sentences", []):
                if sent.get("ar"):
                    texts.add(str(sent["ar"]))
            for cl in s.get("cloze_exercises", []):
                if cl.get("sentence_ar_blank") and cl.get("answer"):
                    texts.add(cl["sentence_ar_blank"].replace("______", cl["answer"]))
            for q in s.get("comprehension", []):
                opts = q.get("options_ar", [])
                ci = q.get("correct_index", 0)
                if 0 <= ci < len(opts):
                    texts.add(str(opts[ci]))

    # 3. Level B (30 Mullah Nasreddin Anecdotes, grammar examples, morals, cloze, comprehension)
    lb_path = DATA_DIR / "arabic_levelb_nasreddin.json"
    if lb_path.exists():
        lb = json.loads(lb_path.read_text(encoding="utf-8"))
        for a in lb.get("anecdotes", []):
            if a.get("title_ar"):
                texts.add(str(a["title_ar"]))
            moral = a.get("moral") or {}
            if moral.get("ar"):
                texts.add(str(moral["ar"]))
            for sent in a.get("sentences", []):
                if sent.get("ar"):
                    texts.add(str(sent["ar"]))
            for ex in (a.get("grammar") or {}).get("examples", []):
                if ex.get("ar"):
                    texts.add(str(ex["ar"]))
            for ge in a.get("grammar_exercises", []):
                opts = ge.get("options", [])
                ci = ge.get("correct_index", 0)
                if 0 <= ci < len(opts):
                    texts.add(str(opts[ci]))
            for cl in a.get("cloze_exercises", []):
                if cl.get("sentence_ar_blank") and cl.get("answer"):
                    texts.add(cl["sentence_ar_blank"].replace("______", cl["answer"]))
            for q in a.get("comprehension", []):
                opts = q.get("options_ar", [])
                ci = q.get("correct_index", 0)
                if 0 <= ci < len(opts):
                    texts.add(str(opts[ci]))

    # 4. Level C (Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik — 68 chapters, verses, Schawāhid, Iʿrāb)
    lc_path = DATA_DIR / "arabic_levelc_ibn_aqil.json"
    if lc_path.exists():
        lc = json.loads(lc_path.read_text(encoding="utf-8"))
        for ch in lc.get("chapters", []):
            if ch.get("title_ar"):
                texts.add(str(ch["title_ar"]))
            for vs in ch.get("verses", []):
                for k in ("ar_full", "ar_sadr", "ar_ajuz"):
                    if vs.get(k):
                        texts.add(str(vs[k]))
            for sh in ch.get("shawahid", []):
                if sh.get("ar"):
                    texts.add(str(sh["ar"]))
            for blk in ch.get("irab_blocks", []):
                w = str(blk.get("word_ar", "")).strip()
                if w and "⟹" not in w and not w.startswith("("):
                    texts.add(w)
            for cl in ch.get("verse_cloze", []):
                if cl.get("verse_ar_blank") and cl.get("answer"):
                    texts.add(cl["verse_ar_blank"].replace("______", cl["answer"]))
                if cl.get("answer"):
                    texts.add(str(cl["answer"]))

    # Normalize & deduplicate by exact hash key
    by_key: dict[str, str] = {}
    for t in texts:
        clean = " ".join(t.strip().split())
        if clean:
            by_key[bundled_audio_key(clean)] = clean
    return list(by_key.values())


def synth_one(text: str, espeak_bin: str, ffmpeg_bin: str, tmp_dir: Path) -> tuple[str, bool]:
    key = bundled_audio_key(text)
    out_mp3 = OUT_DIR / f"ar_{key}.mp3"
    if out_mp3.exists() and out_mp3.stat().st_size > 200:
        return key, False
    wav_p = tmp_dir / f"ar_{key}.wav"
    try:
        subprocess.run(
            [espeak_bin, "-v", "ar", "-s", "134", "-p", "48", "-w", str(wav_p), text],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=10,
        )
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(wav_p),
                "-ar",
                "16000",
                "-ac",
                "1",
                "-b:a",
                "20k",
                str(out_mp3),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=10,
        )
        return key, True
    finally:
        if wav_p.exists():
            wav_p.unlink(missing_ok=True)


def main() -> None:
    espeak_bin = shutil.which("espeak-ng") or shutil.which("espeak")
    ffmpeg_bin = shutil.which("ffmpeg")
    if not espeak_bin or not ffmpeg_bin:
        raise SystemExit("espeak-ng and ffmpeg are required to build the local bundled audio pack.")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = collect_all_arabic_texts()
    print(f"Building local Arabic audio pack for {len(items)} unique vocalized phrases...")

    created = 0
    with tempfile.TemporaryDirectory(prefix="bayan_audio_build_") as td:
        tmp_dir = Path(td)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            futs = [ex.submit(synth_one, t, espeak_bin, ffmpeg_bin, tmp_dir) for t in items]
            for fut in concurrent.futures.as_completed(futs):
                _k, was_new = fut.result()
                if was_new:
                    created += 1

    files = list(OUT_DIR.glob("ar_*.mp3"))
    total_mb = sum(f.stat().st_size for f in files) / (1024 * 1024)
    print(f"Local audio pack ready: {len(files)} MP3 files ({created} newly created), total {total_mb:.2f} MB in {OUT_DIR}")


if __name__ == "__main__":
    main()
