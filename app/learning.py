"""Vocabulary trainer logic: word pool, spaced repetition, quiz rounds, spelling and import.

No Qt in here, so everything can be tested without a window.
"""

from __future__ import annotations

import json
import random
import re
import shutil
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "app" / "data"
LEARNING_PATH = DATA_DIR / "learning.json"
TIMINGS_PATH = DATA_DIR / "audio_timings.json"
OWN_DIR = DATA_DIR / "custom_templates"

INTERVALS = (0, 1, 3, 7, 16, 35, 90)  # days until the next review, per box
ROUND_SIZE = 10

_MARKS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
_EDGE = " .,;:!?،؛؟«»\"'()[]…"
# Function words teach little as flash cards.
_PARTICLES = set(
    "في من الى إلى على عن أن إن أنه إنه أنها إنها أنهم إلا الا ثم قد لا ما لم لن هو هي هم له لها لهم به بها بهم فيه فيها "
    "منه منها منهم عليه عليها عليهم إليه إليها إليهم مع بين كان كانت حتى لكن ولكن الذي التي الذين هذا هذه ذلك الله لله".split()
)


def plain(text: str) -> str:
    """Word without vowel signs."""
    return _MARKS.sub("", text)


def letters(text: str) -> list[str]:
    """The letters that have to be written, without vowel signs, spaces and punctuation."""
    return [c for c in plain(text) if c.isalpha()]


# --------------------------------------------------------------------- words
@dataclass(frozen=True)
class Word:
    ar: str
    de: str
    latin: str = ""
    image: str = ""
    audio: str = ""  # own recording
    sentence: str = ""  # the word is spoken inside this recorded sentence ...
    index: int = -1  # ... at this position


def _meanings(de: str) -> set[str]:
    de = re.sub(r"\(.*?\)", "", de).lower()
    parts = (re.sub(r"^(der|die|das|und|so|da|ein|eine)\s+", "", p.strip()) for p in re.split(r"[/,;·]", de))
    return {p for p in parts if p}


def confusable(a: Word, b: Word) -> bool:
    """Two words that must not appear together as right and wrong answer."""
    return plain(a.ar) == plain(b.ar) or bool(_meanings(a.de) & _meanings(b.de)) or bool(a.image and a.image == b.image)


@dataclass
class Topic:
    id: str
    de: str
    ar: str
    words: list[Word] = field(default_factory=list)
    sentences: list[tuple[str, str]] = field(default_factory=list)  # Arabic, German


def _add(topic: Topic, word: Word) -> None:
    if word.ar and word.de and all(plain(w.ar) != plain(word.ar) for w in topic.words):
        topic.words.append(word)


def build_topics(level1: dict[str, Any], level2: dict[str, Any], quran: dict[str, Any],
                 own: Iterable[Word] = ()) -> list[Topic]:
    topics: list[Topic] = []
    photos: dict[str, Word] = {}
    for group in dict.fromkeys(x.get("group_de", "") for x in level1.get("letters", [])):
        members = [x for x in level1["letters"] if x.get("group_de", "") == group]
        t = Topic(f"l1:{group}", f"Stufe 1 · {group.split('·')[-1].strip()}",
                  f"المستوى ١ · {members[0].get('group_ar', '').split('·')[-1].strip()}")
        for letter in members:
            for w in letter.get("words", []):
                word = Word(w["ar"], w.get("de", ""), w.get("latin", ""), w.get("image_url", ""), w.get("audio_url", ""))
                photos.setdefault(word.ar, word)
                _add(t, word)
        topics.append(t)
    for theme in level2.get("themes", []):
        t = Topic(f"l2:{theme['id']}", f"Stufe 2 · {theme['name_de'].split('·')[-1].strip()}",
                  f"المستوى ٢ · {theme['name_ar'].split('·')[-1].strip()}")
        for story in level2.get("stories", []):
            if story.get("theme_id") == theme["id"]:
                for w in story.get("level1_words", []) + story.get("modern_words", []):
                    _add(t, photos.get(w["ar"]) or Word(w["ar"], w.get("de", ""), w.get("latin", "")))
        topics.append(t)
    for story in quran.get("stories", []):
        t = Topic(f"q:{story['id']}", f"Koran · {story['title_de'].split('—')[0].strip()}", f"القرآن · {story['title_ar']}")
        for scene in story.get("scenes", []):
            t.sentences.append((scene["ar"], scene["de"]))
            for i, w in enumerate(scene.get("words", [])):
                ar = w["ar"].strip(_EDGE)
                if len(letters(ar)) >= 3 and plain(ar) not in _PARTICLES and "الله" not in plain(ar):
                    _add(t, Word(ar, w.get("de", ""), w.get("latin", ""), sentence=scene["ar"], index=i))
        topics.append(t)
    own = list(own)
    if own:
        topics.append(Topic("own", "Eigene Wörter", "كلماتي", own))
    return [t for t in topics if t.words]


# --------------------------------------------------------- spaced repetition
class LearningStore:
    """Remembers answers per word and plans the next review."""

    def __init__(self, path: Path = LEARNING_PATH) -> None:
        self.path = path
        self.data: dict[str, dict[str, Any]] = {}
        if path.is_file():
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                self.data = {k: v for k, v in raw.items() if isinstance(v, dict)} if isinstance(raw, dict) else {}
            except (json.JSONDecodeError, UnicodeDecodeError):
                path.replace(path.with_suffix(".defekt"))  # keep the broken file instead of overwriting it

    def answer(self, word: str, good: bool, today: date | None = None) -> None:
        """Right: one box further. Wrong: again tomorrow. Only one step forward per due date."""
        now = today or date.today()
        e = self.data.setdefault(word, {"right": 0, "wrong": 0, "box": 0, "due": now.isoformat()})
        e["right" if good else "wrong"] = e.get("right" if good else "wrong", 0) + 1
        if good and e.get("due", "") > now.isoformat():
            return
        e["box"] = min(e.get("box", 0) + 1, len(INTERVALS) - 1) if good else 1
        e["due"] = (now + timedelta(days=INTERVALS[e["box"]])).isoformat()

    def weakness(self, word: str) -> float:
        """0 = safe, 1 = always wrong; unknown words are in the middle."""
        e = self.data.get(word, {})
        r, f = e.get("right", 0), e.get("wrong", 0)
        return (f + 1) / (r + f + 2)

    def safe(self, word: str) -> bool:
        e = self.data.get(word, {})
        return e.get("right", 0) >= 2 and e.get("right", 0) > e.get("wrong", 0)

    def due(self, words: Iterable[Word], today: date | None = None) -> list[Word]:
        now = (today or date.today()).isoformat()
        found = {w.ar: w for w in words if self.data.get(w.ar, {}).get("due", "9999") <= now}
        return sorted(found.values(), key=lambda w: self.data[w.ar]["due"])

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)


# --------------------------------------------------------------------- quiz
@dataclass
class Question:
    kind: str
    word: Word
    right: str
    options: list[str]
    images: dict[str, str] = field(default_factory=dict)


SIMILAR = ("بتثني", "جحخ", "دذ", "رز", "سشص", "صضس", "طظت", "عغ", "فق", "كق", "حه", "ذظز", "دض")


def misspellings(word: str, rng: random.Random, count: int = 3) -> list[str]:
    """The word with exactly one similar but wrong letter."""
    found = {word[:i] + n + word[i + 1:] for i, c in enumerate(word) for g in SIMILAR if c in g for n in g if n != c}
    return rng.sample(sorted(found), min(count, len(found)))


def distractors(word: Word, pool: Iterable[Word], rng: random.Random, count: int = 3, *, image: bool = False) -> list[Word]:
    pool = [w for w in pool if w.image or not image]
    rng.shuffle(pool)
    chosen: list[Word] = []
    for w in pool:
        if len(chosen) == count:
            break
        if not any(confusable(w, x) for x in (word, *chosen)):
            chosen.append(w)
    return chosen


def make_round(words: list[Word], pool: list[Word], rng: random.Random | None = None, count: int = ROUND_SIZE,
               weakness: Callable[[str], float] = lambda _w: 0.5) -> list[Question]:
    """Mixed questions. Unsafe words come more often, no question twice, never the same kind in a row."""
    rng = rng or random.Random()
    questions: list[Question] = []
    seen: set[tuple[str, str]] = set()
    last = ""
    if not words:
        return []
    weights = [weakness(w.ar) for w in words]
    for _ in range(count * 30):
        if len(questions) == count:
            break
        w = rng.choices(words, weights)[0]
        kinds = ["meaning", "word", "hear_meaning", "hear_word", "spelling"]
        if w.image:
            kinds += ["hear_image", "image_word"]
        kind = rng.choice([k for k in kinds if k != last])
        if (kind, w.ar) in seen:
            continue
        seen.add((kind, w.ar))
        if kind == "spelling":
            wrong = misspellings(w.ar, rng)
            right, images = w.ar, {}
        else:
            others = distractors(w, pool, rng, image=kind == "hear_image")
            attr = "de" if kind in ("meaning", "hear_meaning") else "ar"
            right, wrong = getattr(w, attr), [getattr(x, attr) for x in others]
            images = {x.ar: x.image for x in (w, *others)} if kind == "hear_image" else {}
        if len(wrong) < 3:
            continue
        options = [right, *wrong]
        rng.shuffle(options)
        questions.append(Question(kind, w, right, options, images))
        last = kind
    return questions


def pick_pairs(words: list[Word], pool: list[Word], rng: random.Random, count: int = 6) -> list[Word]:
    own, rest = list(words), list(pool)
    rng.shuffle(own)
    rng.shuffle(rest)
    chosen: list[Word] = []
    for w in own + rest:
        if len(chosen) < count and not any(confusable(w, x) for x in chosen):
            chosen.append(w)
    return chosen


# ----------------------------------------------------------------- spelling
KEYBOARD = "ابتثجحخدذرزسشصضطظعغفقكلمنهويءأإآؤئةى"
_HINTS = {"أ": "Alif mit Hamza darüber", "إ": "Alif mit Hamza darunter", "آ": "Alif mit Madda", "ا": "Alif ohne Hamza",
          "ة": "Ta marbuta", "ه": "Ha", "ى": "Alif maqsura (ohne Punkte)", "ي": "Ya (mit zwei Punkten)",
          "ؤ": "Waw mit Hamza", "ئ": "Ya mit Hamza", "ء": "Hamza"}


class Speller:
    """Checks a word letter by letter."""

    def __init__(self, word: str) -> None:
        self.letters = letters(word)
        self.pos = self.errors = self._here = 0

    @property
    def done(self) -> bool:
        return self.pos >= len(self.letters)

    @property
    def expected(self) -> str:
        return "" if self.done else self.letters[self.pos]

    def type(self, char: str) -> bool:
        if self.done:
            return False
        if char == self.expected:
            self.pos += 1
            self._here = 0
            return True
        self.errors += 1
        self._here += 1
        return False

    def hint(self) -> str:
        """After two mistakes at the same place."""
        return _HINTS.get(self.expected, self.expected) if self._here >= 2 else ""


# ------------------------------------------------------------------ timings
class Timings:
    """Word times (ms) inside the bundled sentence recordings, keyed like the audio files."""

    def __init__(self, path: Path = TIMINGS_PATH) -> None:
        try:
            self._data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self._data = {}

    def __len__(self) -> int:
        return len(self._data)

    def get(self, key: str) -> dict[str, Any] | None:
        return self._data.get(key)

    @staticmethod
    def word_at(entry: dict[str, Any], ms: float) -> int:
        """Index of the word being spoken; a word stays marked until the next one starts."""
        found = -1
        for i, (start, _end) in enumerate(entry["words"]):
            if start <= ms:
                found = i
        return found

    @staticmethod
    def segment(entry: dict[str, Any], index: int) -> tuple[int, int] | None:
        """Start and end for playing a single word without touching its neighbours."""
        words = entry["words"]
        if not 0 <= index < len(words) or words[index][1] <= words[index][0]:
            return None
        start, end = words[index]
        before = words[index - 1][1] if index else 0
        after = words[index + 1][0] if index + 1 < len(words) else entry["ms"]
        return max(0, start - 90, (before + start) // 2), min(entry["ms"], end + 260, max(end, after - 30))


# ------------------------------------------------------------------- import
def parse_word_list(text: str) -> tuple[list[dict[str, str]], list[str]]:
    """One word per line: Wort | Umschrift | Bedeutung | Bild | Ton. Separators: | ; or tab."""
    rows, problems = [], []
    for n, line in enumerate(text.lstrip("\ufeff").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        sep = next((s for s in "|\t;" if s in line), "|")
        cells = [c.strip() for c in line.split(sep)] + [""] * 5
        if not letters(cells[0]) or not all("\u0600" <= c <= "\u06ff" for c in letters(cells[0])):
            problems.append(f"Zeile {n}: Am Anfang steht kein arabisches Wort.")
        elif not cells[2]:
            problems.append(f"Zeile {n}: Die Bedeutung fehlt.")
        else:
            rows.append(dict(zip(("ar", "latin", "de", "image", "audio"), cells)))
    return rows, problems


class OwnWords:
    """Imported words. The folder is kept by ZIP updates."""

    def __init__(self, folder: Path = OWN_DIR) -> None:
        self.folder, self.path = folder, folder / "own_words.json"

    def load(self) -> list[Word]:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            return [Word(r["ar"], r["de"], r.get("latin", ""), self._abs(r.get("image")), self._abs(r.get("audio"))) for r in raw]
        except (OSError, ValueError, KeyError, TypeError):
            return []

    def _abs(self, name: str | None) -> str:
        return str(self.folder / "own_media" / name) if name else ""

    def import_file(self, file: Path) -> tuple[int, list[str]]:
        rows, problems = parse_word_list(file.read_text(encoding="utf-8-sig"))
        try:
            have = {r["ar"]: r for r in json.loads(self.path.read_text(encoding="utf-8"))}
        except (OSError, ValueError, KeyError, TypeError):
            have = {}
        media = self.folder / "own_media"
        media.mkdir(parents=True, exist_ok=True)
        for r in rows:
            for kind in ("image", "audio"):
                name = r[kind]
                if not name:
                    continue
                source = file.parent / Path(name).name  # only files next to the list
                if source.is_file():
                    shutil.copy2(source, media / source.name)
                    r[kind] = source.name
                else:
                    problems.append(f"{r['ar']}: Datei „{name}“ nicht gefunden.")
                    r[kind] = ""
            have[r["ar"]] = r
        if rows:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(list(have.values()), ensure_ascii=False, indent=1), encoding="utf-8")
            tmp.replace(self.path)
        return len(rows), problems
