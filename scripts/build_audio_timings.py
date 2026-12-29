#!/usr/bin/env python3
"""Finds out when each word is spoken in the bundled sentence recordings -> app/data/audio_timings.json.

Only needed after recordings have been added or replaced. Needs ffmpeg and: pip install torch transformers
Speech model: https://huggingface.co/jonatasgrosman/wav2vec2-large-xlsr-53-arabic (Apache 2.0)
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.template_store import TemplateStore  # noqa: E402
from qt_app.audio_engine import bundled_audio_key, find_bundled_audio  # noqa: E402

MODEL = "jonatasgrosman/wav2vec2-large-xlsr-53-arabic"
OUT = ROOT / "app" / "data" / "audio_timings.json"


def sentences() -> Iterator[str]:
    store = TemplateStore()
    for story in store.get_quran_stories()["stories"]:
        yield from (scene["ar"] for scene in story["scenes"])
        yield story["moral_ar"]
    for story in store.get_level2_stories()["stories"]:
        yield from (x["ar"] for x in story["sentences"])
    for anecdote in store.get_levelb_nasreddin()["anecdotes"]:
        yield from (x["ar"] for x in anecdote["sentences"])
        yield anecdote["moral"]["ar"]
    for chapter in store.get_levelc_ibnaqil()["chapters"]:
        yield from (v["ar_full"] for v in chapter["verses"])


def align(logp: np.ndarray, tokens: list[int], blank: int) -> list[int]:
    """CTC Viterbi path: for every frame the state, odd states are tokens."""
    frames, states = logp.shape[0], 2 * len(tokens) + 1
    symbol = np.full(states, blank)
    symbol[1::2] = tokens
    skip = np.zeros(states, bool)
    skip[3::2] = symbol[3::2] != symbol[1:-2:2]
    score = np.full(states, -1e9)
    score[0], score[1] = logp[0, blank], logp[0, tokens[0]]
    back = np.zeros((frames, states), np.int8)
    for t in range(1, frames):
        stay, one = score, np.r_[-1e9, score[:-1]]
        two = np.where(skip, np.r_[-1e9, -1e9, score[:-2]], -1e9)
        back[t] = np.argmax(np.stack([stay, one, two]), 0)
        score = np.choose(back[t], [stay, one, two]) + logp[t, symbol]
    s = states - 1 if score[-1] > score[-2] else states - 2
    path = [s]
    for t in range(frames - 1, 0, -1):
        s -= int(back[t, s])
        path.append(s)
    return path[::-1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="also recalculate sentences that already have times")
    args = parser.parse_args()
    import torch
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

    processor = Wav2Vec2Processor.from_pretrained(MODEL)
    model = Wav2Vec2ForCTC.from_pretrained(MODEL).eval()
    vocab, blank = processor.tokenizer.get_vocab(), processor.tokenizer.pad_token_id
    result = {} if args.all or not OUT.exists() else json.loads(OUT.read_text(encoding="utf-8"))
    todo = [t for t in dict.fromkeys(sentences()) if bundled_audio_key(t) not in result and find_bundled_audio(t)]
    for n, text in enumerate(todo, 1):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(find_bundled_audio(text)), "-ar", "16000", "-ac", "1",
                              "-f", "s16le", "-"], capture_output=True, check=True).stdout
        pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        with torch.inference_mode():
            logp = model(processor(pcm, sampling_rate=16000, return_tensors="pt").input_values).logits[0].log_softmax(-1).numpy()
        tokens, owner = [], []
        for i, word in enumerate(text.split()):
            for c in re.sub("[\u064b-\u065f\u0670\u0640]", "", word):
                if c in vocab and c != "|":
                    tokens.append(vocab[c])
                    owner.append(i)
        ms = len(pcm) / 16
        frame = ms / len(logp)
        words: list[list[int] | None] = [None] * len(text.split())
        for f, s in enumerate(align(logp, tokens, blank)):
            if s % 2:
                i = owner[s // 2]
                words[i] = [words[i][0] if words[i] else round(f * frame), round((f + 1) * frame)]
        for i, w in enumerate(words):  # punctuation without sound
            if w is None:
                end = words[i - 1][1] if i else 0
                words[i] = [end, end]
        result[bundled_audio_key(text)] = {"ms": round(ms), "words": words}
        if n % 50 == 0:
            print(f"{n}/{len(todo)}", flush=True)
    OUT.write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")
    print(f"{len(result)} sentences -> {OUT}")


if __name__ == "__main__":
    main()
