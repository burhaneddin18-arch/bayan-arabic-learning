import json
import random
from datetime import date, timedelta

import pytest

from app import learning
from app.learning import LearningStore, OwnWords, Speller, Timings, Word
from app.template_store import TemplateStore


@pytest.fixture(scope="module")
def topics():
    s = TemplateStore()
    return learning.build_topics(s.get_template(), s.get_level2_stories(), s.get_quran_stories())


def test_word_pool_covers_all_levels(topics):
    kinds = {t.id.split(":")[0] for t in topics}
    assert kinds == {"l1", "l2", "q"}
    words = [w for t in topics for w in t.words]
    assert len({w.ar for w in words}) > 1200
    assert all(w.ar and w.de for w in words)
    assert sum(bool(w.image) for t in topics if t.id.startswith("l1") for w in t.words) >= 85


def test_words_of_a_scene_point_to_themselves(topics):
    for t in topics:
        for w in t.words:
            if w.sentence:
                assert w.sentence.split()[w.index].strip(learning._EDGE) == w.ar


def test_review_dates_grow_and_fall_back(tmp_path):
    s, day = LearningStore(tmp_path / "l.json"), date(2027, 1, 1)
    steps = []
    for _ in range(4):
        s.answer("بيت", True, day)
        due = date.fromisoformat(s.data["بيت"]["due"])
        steps.append((due - day).days)
        day = due
    assert steps == [1, 3, 7, 16]
    s.answer("بيت", False, day)
    assert s.data["بيت"]["due"] == (day + timedelta(days=1)).isoformat()


def test_only_one_step_per_day(tmp_path):
    s, day = LearningStore(tmp_path / "l.json"), date(2027, 1, 1)
    for _ in range(5):
        s.answer("بيت", True, day)
    assert s.data["بيت"]["box"] == 1 and s.data["بيت"]["right"] == 5


def test_due_words_and_saving(tmp_path):
    s, day = LearningStore(tmp_path / "l.json"), date(2027, 1, 1)
    a, b = Word("بيت", "Haus"), Word("باب", "Tür")
    s.answer(a.ar, True, day)
    s.save()
    again = LearningStore(tmp_path / "l.json")
    assert again.due([a, b], day) == [] and again.due([a, b, a], day + timedelta(days=1)) == [a]


def test_broken_progress_is_kept(tmp_path):
    p = tmp_path / "l.json"
    p.write_text("{kaputt")
    assert LearningStore(p).data == {} and p.with_suffix(".defekt").read_text() == "{kaputt"


def test_round_is_fair(topics):
    pool = [w for t in topics for w in t.words]
    for t in topics:
        for seed in range(3):
            qs = learning.make_round(t.words, pool, random.Random(seed))
            assert len(qs) == learning.ROUND_SIZE, t.id
            assert len({(q.kind, q.word.ar) for q in qs}) == len(qs)
            assert all(a.kind != b.kind for a, b in zip(qs, qs[1:]))
            for q in qs:
                assert q.options.count(q.right) == 1 and len(set(q.options)) == 4


def test_no_second_right_answer(topics):
    a, b = Word("بيت", "Haus / Heim"), Word("دار", "das Haus")
    assert learning.confusable(a, b)
    assert not learning.confusable(a, Word("باب", "Tür"))


def test_misspelling_changes_one_letter():
    for x in learning.misspellings("كِتَاب", random.Random(1)):
        assert len(x) == len("كِتَاب") and sum(p != q for p, q in zip(x, "كِتَاب")) == 1


def test_speller_ignores_vowel_signs_and_gives_hint():
    s = Speller("أَسَد")
    assert s.letters == ["أ", "س", "د"]
    assert not s.type("ا") and s.hint() == ""
    assert not s.type("ا") and s.hint() == "Alif mit Hamza darüber"
    assert all(s.type(c) for c in "أسد") and s.done and s.errors == 2


def test_every_word_can_be_typed_on_the_keyboard(topics):
    for t in topics:
        for w in t.words:
            assert set(learning.letters(w.ar)) <= set(learning.KEYBOARD), w.ar


def test_import(tmp_path):
    (tmp_path / "haus.jpg").write_bytes(b"x")
    f = tmp_path / "w.txt"
    f.write_text("#Liste\nبَيْت | bayt | Haus | haus.jpg\nقَلَم;qalam;Stift;fehlt.jpg\nHaus | x | y\nبَاب | bāb\n", encoding="utf-8")
    own = OwnWords(tmp_path / "own")
    count, problems = own.import_file(f)
    assert count == 2 and len(problems) == 3
    words = own.load()
    assert [w.de for w in words] == ["Haus", "Stift"] and words[0].image.endswith("haus.jpg") and words[1].image == ""


def test_import_cannot_leave_its_folder(tmp_path):
    (tmp_path / "geheim.txt").write_text("x")
    (tmp_path / "in").mkdir()
    f = tmp_path / "in" / "w.txt"
    f.write_text("بَيْت | bayt | Haus | ../geheim.txt", encoding="utf-8")
    own = OwnWords(tmp_path / "own")
    own.import_file(f)
    assert own.load()[0].image == ""


def test_timings_cover_every_sentence():
    from qt_app.audio_engine import bundled_audio_key

    t, s = Timings(), TemplateStore()
    texts = [c["ar"] for q in s.get_quran_stories()["stories"] for c in q["scenes"]]
    texts += [x["ar"] for q in s.get_level2_stories()["stories"] for x in q["sentences"]]
    texts += [x["ar"] for q in s.get_levelb_nasreddin()["anecdotes"] for x in q["sentences"]]
    for text in texts:
        e = t.get(bundled_audio_key(text))
        assert e and len(e["words"]) == len(text.split()), text
        flat = [x for w in e["words"] for x in w]
        assert flat == sorted(flat) and flat[-1] <= e["ms"]


def test_segment_stays_between_neighbours():
    e = {"ms": 3000, "words": [[100, 500], [600, 900], [1500, 2000]]}
    assert Timings.segment(e, 1) == (550, 1160)
    assert Timings.segment(e, 5) is None
    assert [Timings.word_at(e, ms) for ms in (0, 100, 550, 700, 2900)] == [-1, 0, 0, 1, 2]


def test_update_keeps_learning_data():
    from app import updater

    assert "app/data/learning.json" in updater.PRESERVED_PATHS
    assert "app/data/recordings/" in updater.PRESERVED_PREFIXES
    assert json.loads(json.dumps(sorted(updater.ALLOWED_TOP_LEVEL)))
