#!/usr/bin/env python3
"""
Pre-generates a 100 % local bundled HUMAN-LIKE NEURAL Arabic MP3 audio pack
inside static/media/audio/bundled/ using Microsoft Neural Arabic Voice
('ar-SA-HamedNeural' via edge-tts + ffmpeg 22.05 kHz 24 kbps mono).

Covers EVERY Arabic letter, vowel, word, statement, Level-2 comic dialogue/proverb,
Level-B Mullah Nasreddin anecdote/grammar example, and Level-C Sharḥ Ibn ʿAqīl
Alfiyya verse, hemistich, Schāhid example, Iʿrāb word, and Mindmap term.

Result: Studio-quality human-like Arabic pronunciation 100 % locally on Windows,
macOS, and Linux — zero downloads and zero espeak-ng needed on the user's PC!
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "app" / "data"
OUT_DIR = ROOT / "static" / "media" / "audio" / "bundled"
MANIFEST_PATH = OUT_DIR / "voice_manifest.json"

NEURAL_VOICE = "ar-SA-HamedNeural"
NEURAL_RATE = "-6%"


def bundled_audio_key(text: str) -> str:
    norm = " ".join((text or "").strip().split())
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:12]


def collect_all_arabic_texts() -> list[str]:
    texts: set[str] = {
        "السَّلَامُ عَلَيْكُمْ! مَرْحَبًا بِكَ فِي بَيَان.",
        "السَّلَامُ عَلَيْكُمْ! أَهْلًا بِكَ فِي بَيَان.",
        "السَّلَامُ عَلَيْكُمْ",
    }

    # 1. Level 1 Template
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

    # 2. Level 2 (100 Comic Stories & Proverbs)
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

    # 3. Level B (30 Mullah Nasreddin Anecdotes & Grammar)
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
            gram = a.get("grammar") or {}
            if gram.get("topic_ar"):
                texts.add(str(gram["topic_ar"]))
            for ex in gram.get("examples", []):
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

    # 4. Level C (Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik — 68 chapters + Mindmaps)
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
                w = str(blk.get("word_ar", "")).replace("(", "").replace(")", "").split("⟹")[-1].strip()
                if w:
                    texts.add(w)
            for term in (ch.get("sharh") or {}).get("word_by_word", []):
                if term.get("ar"):
                    texts.add(str(term["ar"]))
            for cl in ch.get("verse_cloze", []):
                if cl.get("verse_ar_blank") and cl.get("answer"):
                    texts.add(cl["verse_ar_blank"].replace("______", cl["answer"]))
                if cl.get("answer"):
                    texts.add(str(cl["answer"]))

    # 5. Quran stories (scenes and morals)
    q_path = DATA_DIR / "arabic_quran_stories.json"
    if q_path.exists():
        for st in json.loads(q_path.read_text(encoding="utf-8")).get("stories", []):
            texts.update(str(sc["ar"]) for sc in st.get("scenes", []) if sc.get("ar"))
            if st.get("moral_ar"):
                texts.add(str(st["moral_ar"]))

    by_key: dict[str, str] = {}
    for t in texts:
        clean = " ".join(t.strip().split())
        if clean:
            by_key[bundled_audio_key(clean)] = clean
    return list(by_key.values())


def _fallback_espeak(text: str, out_mp3: Path, espeak_bin: str | None, ffmpeg_bin: str, tmp_dir: Path, key: str) -> bool:
    if not espeak_bin:
        return False
    wav_p = tmp_dir / f"fb_{key}.wav"
    try:
        subprocess.run(
            [espeak_bin, "-v", "ar", "-s", "132", "-p", "48", "-w", str(wav_p), text],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
        )
        subprocess.run(
            [ffmpeg_bin, "-y", "-loglevel", "error", "-i", str(wav_p), "-ar", "24000", "-ac", "1", "-b:a", "64k", str(out_mp3)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
        )
        return True
    except Exception:
        return False
    finally:
        wav_p.unlink(missing_ok=True)


async def synth_one_neural(
    text: str,
    sem: asyncio.Semaphore,
    ffmpeg_bin: str,
    espeak_bin: str | None,
    tmp_dir: Path,
    force: bool,
    done_keys: set[str],
) -> tuple[str, str]:
    import edge_tts

    key = bundled_audio_key(text)
    out_mp3 = OUT_DIR / f"ar_{key}.mp3"
    if not force and key in done_keys and out_mp3.exists() and out_mp3.stat().st_size > 400:
        return key, "skipped"

    raw_mp3 = tmp_dir / f"raw_{key}.mp3"
    # Replace em-dash with comma pause for smooth poetic recitation
    spoken = text.replace("—", "،").replace("·", "،")
    async with sem:
        for attempt in range(4):
            try:
                comm = edge_tts.Communicate(spoken, NEURAL_VOICE, rate=NEURAL_RATE)
                await comm.save(str(raw_mp3))
                if raw_mp3.exists() and raw_mp3.stat().st_size > 200:
                    # Trim leading silence gently; keep the full sample rate of the voice
                    proc = await asyncio.create_subprocess_exec(
                        ffmpeg_bin, "-y", "-loglevel", "error",
                        "-i", str(raw_mp3),
                        "-af", "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-45dB",
                        "-ar", "24000", "-ac", "1", "-b:a", "64k",
                        str(out_mp3),
                        stdout=asyncio.subprocess.DEVNULL,
                        stderr=asyncio.subprocess.DEVNULL,
                    )
                    await proc.wait()
                    raw_mp3.unlink(missing_ok=True)
                    if out_mp3.exists() and out_mp3.stat().st_size > 200:
                        return key, "neural"
            except Exception:
                raw_mp3.unlink(missing_ok=True)
                await asyncio.sleep(0.6 * (attempt + 1))

    # Rare fallback if a 1-char diacritic fails neural TTS
    ok = await asyncio.to_thread(_fallback_espeak, text, out_mp3, espeak_bin, ffmpeg_bin, tmp_dir, key)
    return key, ("fallback" if ok else "failed")


async def run_build(force_rebuild: bool, concurrency: int) -> None:
    ffmpeg_bin = shutil.which("ffmpeg")
    espeak_bin = shutil.which("espeak-ng") or shutil.which("espeak")
    if not ffmpeg_bin:
        raise SystemExit("ffmpeg is required to build the local bundled neural audio pack.")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = collect_all_arabic_texts()

    done_keys: set[str] = set()
    if MANIFEST_PATH.exists() and not force_rebuild:
        try:
            m = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            if m.get("voice") == NEURAL_VOICE:
                done_keys = set(m.get("neural_keys", []))
        except Exception:
            pass

    print(
        f"Building HUMAN NEURAL Arabic audio pack ({NEURAL_VOICE}) for {len(items)} unique phrases "
        f"(already neural: {len(done_keys)}, force={force_rebuild}, concurrency={concurrency})...",
        flush=True,
    )

    t0 = time.time()
    sem = asyncio.Semaphore(concurrency)
    counts = {"neural": 0, "skipped": 0, "fallback": 0, "failed": 0}
    neural_keys = set(done_keys)

    with tempfile.TemporaryDirectory(prefix="bayan_neural_audio_") as td:
        tmp_dir = Path(td)
        tasks = [
            asyncio.create_task(
                synth_one_neural(txt, sem, ffmpeg_bin, espeak_bin, tmp_dir, force_rebuild, done_keys)
            )
            for txt in items
        ]
        completed = 0
        for fut in asyncio.as_completed(tasks):
            key, status = await fut
            counts[status] += 1
            if status in ("neural", "skipped"):
                neural_keys.add(key)
            completed += 1
            if completed % 250 == 0 or completed == len(items):
                elapsed = time.time() - t0
                print(
                    f"  Progress: {completed}/{len(items)} "
                    f"(neural={counts['neural']}, skipped={counts['skipped']}, fb={counts['fallback']}, fail={counts['failed']}) "
                    f"in {elapsed:.1f}s",
                    flush=True,
                )

    files = list(OUT_DIR.glob("ar_*.mp3"))
    total_mb = sum(f.stat().st_size for f in files) / (1024 * 1024)
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "version": "8.0.0",
                "engine": "neural_prebundled",
                "voice": NEURAL_VOICE,
                "voice_label_de": "Menschliche Neural-Stimme (ar-SA-HamedNeural · 100 % Lokal)",
                "voice_label_ar": "صوت بشري عصبي طبيعي (ar-SA-HamedNeural · محلي ١٠٠٪)",
                "count": len(files),
                "neural_count": len(neural_keys),
                "fallback_count": counts["fallback"],
                "total_mb": round(total_mb, 2),
                "neural_keys": sorted(neural_keys),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(
        f"HUMAN NEURAL audio pack ready: {len(files)} MP3s ({len(neural_keys)} neural, {counts['fallback']} fallback), "
        f"total {total_mb:.2f} MB in {OUT_DIR}",
        flush=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rebuild-neural", action="store_true", help="Rebuild ALL MP3s with human neural voice")
    parser.add_argument("--concurrency", type=int, default=16)
    args = parser.parse_args()
    asyncio.run(run_build(force_rebuild=args.rebuild_neural, concurrency=args.concurrency))


if __name__ == "__main__":
    main()
