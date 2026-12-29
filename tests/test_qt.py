import array
import math
from pathlib import Path

import pytest
from PySide6.QtCore import QElapsedTimer, QPointF
from PySide6.QtTest import QTest

from app.learning import Speller
from qt_app import recorder
from qt_app.audio_engine import OfflineAudioEngine, find_bundled_audio
from qt_app.narration import SpeechPacer, marked
from qt_app.trainer_widgets import WordWriter, WritingPad


class FakeAudio(OfflineAudioEngine):
    """The clock runs, but no player: like a computer without a sound card."""

    def play_file(self, path, **kw):
        super().play_file(path, **kw)
        self.player.stop()


@pytest.fixture
def window(app, monkeypatch, tmp_path):
    from qt_app import main_window
    from qt_app.views import training_view

    monkeypatch.setattr(main_window, "OfflineAudioEngine", FakeAudio)
    monkeypatch.setattr(training_view, "RECORDINGS_DIR", tmp_path / "rec")
    w = main_window.BayanMainWindow(initial_lang="de")
    w.show()
    yield w
    w.audio.stop_speaking()
    w.close()
    w.deleteLater()


def wait(condition, ms=4000):
    t = QElapsedTimer()
    t.start()
    while not condition():
        if t.elapsed() > ms:
            return False
        QTest.qWait(20)
    return True


# ------------------------------------------------------------------ sound
def test_auto_movie_waits_for_the_voice(window):
    v = window.view_quran
    window.switch_tab(8)
    v.select_story(v._stories[0]["id"])
    v.set_pace("normal")
    window.audio.speech_rate = 2.0  # quicker test
    length = window.audio.file_length_ms(find_bundled_audio(v._current["scenes"][0]["ar"])) / 2
    t = QElapsedTimer()
    t.start()
    v.play_auto_movie()
    seen = set()
    assert wait(lambda: seen.add(v._hl_word_idx) or v._scene_idx == 1, 8000)
    assert t.elapsed() >= length
    assert set(range(len(v._current["scenes"][0]["words"]))) <= seen
    v.stop_narration()
    assert not window.audio.is_speaking()


def test_quran_word_is_cut_from_its_scene(window):
    v = window.view_quran
    window.switch_tab(8)
    calls = []
    window.audio.play_file = lambda path, **kw: calls.append((path, kw.get("segment")))
    v.text.clicked.emit(3)
    path, segment = calls[0]
    assert path == find_bundled_audio(v._current["scenes"][v._scene_idx]["ar"])
    assert segment[1] - segment[0] < 2500


def test_story_writes_itself_letter_by_letter(window):
    v = window.view_quran
    window.switch_tab(8)
    v.open_story()  # slow pace from the start
    parts = set()
    assert wait(lambda: parts.add((v._hl_word_idx, round(v.text.written[0], 1))) or v._hl_word_idx == 2)
    assert len({w for i, w in parts if i == 0}) > 4
    assert v.text.written[0] == len(v.text.words[0]["ar"]) and v.text.written[-1] == 0
    v.toggle_reading()
    assert not window.audio.is_speaking()
    assert all(n == len(w["ar"]) for n, w in zip(v.text.written, v.text.words))


def test_word_for_word_speaks_every_word_once(window):
    v = window.view_quran
    window.switch_tab(8)
    calls = []
    window.audio.play_word = lambda word, **kw: calls.append(kw["index"])
    v.set_pace("words")
    v.select_story(v._stories[11]["id"])
    v.play_current_scene()
    for _ in range(600):
        v._tick()
    assert calls == list(range(len(v.text.words)))


def test_carousel_popover_and_practice(window):
    v = window.view_quran
    window.switch_tab(8)
    v.choose()
    v.step_scene(1)
    assert v._current is v._stories[1]
    v.select_story(v._stories[1]["id"])
    v.text.hovered.emit(0)
    pop = v.word_popover
    assert pop.isVisible() and pop.lbl_de.text() == v.text.words[0]["de"]
    assert "·" in pop.lbl_sound.text()
    v.practise()
    t = v.trainer
    assert not pop.isVisible()
    assert t.topic().id == f"q:{v._current['id']}"
    for key in t.method_buttons:
        t.show_method(key)
    t.show_method("order")
    by_word = {b.text(): b for b in t.order_buttons}
    words = [w.strip(".:،()") for w in t.order_words]
    by_word[words[1]].click()
    assert (t.placed, t.slips) == (0, 1)
    for w in words:
        next(b for b in t.order_buttons if b.isEnabled() and b.text() == w).click()
    assert t.placed == len(words) and not t.btn_next.isHidden()
    v.choose()
    v.inp_search.setText("gibt es nicht")
    assert not v.btn_open.isEnabled()
    v.open_story()  # nothing chosen: keeps the last story and does not fail


def test_every_trainer_word_has_sound(window):
    a = window.audio
    silent = [w.ar for w in window.view_training.all_words
              if not find_bundled_audio(w.ar) and not (w.sentence and a.word_segment(w.sentence, w.index))]
    assert silent == []


def test_dialogue_plays_all_sentences_without_cutting(window):
    v = window.view_level2
    window.switch_tab(5)
    window.audio.speech_rate = 12.0
    spoken, original = [], window.audio.play_file

    def play(path, **kw):
        assert not window.audio.is_speaking()
        spoken.append(path)
        original(path, **kw)

    window.audio.play_file = play
    v._play_full_story()
    assert wait(lambda: len(spoken) == len(v._current_story["sentences"]), 15000)
    v._stop_sequence()


def test_pacer_needs_silence(app):
    class Audio:
        speaking = True

        def is_speaking(self):
            return self.speaking

    a, fired = Audio(), []
    p = SpeechPacer(a)
    p.timeout.connect(lambda: fired.append(1))
    p.start()
    QTest.qWait(800)
    assert not fired
    a.speaking = False
    assert wait(lambda: fired, 1500)
    p.stop()


def test_marked_escapes_html():
    assert marked("a <b> c", 1).count("&lt;b&gt;") == 1
    assert "span" not in marked("a b", -1)


def test_mp3_length(app):
    e = OfflineAudioEngine()
    f = next(Path(p) for p in [find_bundled_audio("بَيْت")])
    assert 400 < e.file_length_ms(f) < 3000


def test_curve_has_no_silence():
    s = array.array("h", [0] * 4000 + [int(9000 * math.sin(i / 5)) for i in range(4000)] + [0] * 4000)
    c = recorder.loudness_curve(s, 50)
    assert len(c) == 50 and min(c) > 0.5 and max(c) == 1
    assert recorder.loudness_curve(array.array("h", [0] * 100)) == []


@pytest.mark.parametrize("segment", [None, (300, 900)])
def test_curve_of_a_bundled_file(app, segment):
    got = []
    recorder.CurveReader(find_bundled_audio("أَسَد"), got.append, segment)
    assert wait(lambda: got) and len(got[0]) == 120


def test_recorder_reports_problems(app, tmp_path):
    r, got = recorder.WavRecorder(), []
    r.finished.connect(lambda ok, why: got.append((ok, why)))
    r._target = tmp_path / "a" / "b.wav"
    r.store(array.array("h", [900] * 100), 44100)
    r.store(array.array("h", [5] * 44100), 44100)
    r.store(array.array("h", [900] * 44100), 44100)
    assert got == [(False, "short"), (False, "silent"), (True, "")] and r._target.is_file()


# ---------------------------------------------------------------- writing
def trace(pad, skip_small=False):
    parts = sorted(pad._parts(), key=lambda t: -t.boundingRect().width() * t.boundingRect().height())
    for t in parts[:1] if skip_small else parts:
        b = t.boundingRect()
        for i in range(int(b.width() // 3) + 1):
            col = [QPointF(b.left() + i * 3, b.top() + y) for y in range(0, int(b.height()) + 1, 2)]
            pad.strokes += [[q] for q in col if t.contains(q)]


def test_writing_check(app):
    pad = WritingPad()
    pad.resize(420, 260)
    pad.set_letter("ب")
    assert not pad.good()
    trace(pad, skip_small=True)
    assert not pad.good()  # the dot is missing
    pad.clear_canvas()
    trace(pad)
    assert pad.good(), pad.rate()
    pad.strokes = [[QPointF(5, 5), QPointF(400, 10)]]
    assert not pad.good()


def test_word_writer_reaches_the_end(app):
    w, done = WordWriter("بَيْت", ms_per_letter=30), []
    w.finished.connect(lambda: done.append(1))
    w.write_to(1)
    QTest.qWait(300)
    assert not done
    w.write_to(3)
    assert wait(lambda: done)


# ---------------------------------------------------------------- trainer
@pytest.mark.parametrize("lang", ["de", "ar"])
@pytest.mark.parametrize("theme", ["warm", "dark"])
def test_all_methods_open(window, lang, theme):
    window.apply_theme(theme, save=False)
    window.lang = lang
    window._apply_language()
    window.switch_tab(9)
    v = window.view_training
    for topic in (v.topics[0].id, "q:q01_adam"):
        v.cmb_topic.setCurrentIndex(v.cmb_topic.findData(topic))
        for m in v.method_buttons:
            v.show_method(m)
            QTest.qWait(5)
            assert v.body.count()


def test_quiz_round_plans_reviews(window):
    window.switch_tab(9)
    v = window.view_training
    v.show_method("quiz")
    for i in range(len(v.questions)):
        q = v.questions[v.quiz_pos]
        wrong = next(o for o in q.options if o != q.right)
        v.reply(wrong if i == 0 else q.right)
        v.reply(q.right)  # a second click must not count
        v._next_question()
    assert len(v.wrong) == 1
    assert sum(e["right"] + e["wrong"] for e in v.learned.data.values()) == 10
    assert v.learned.path.is_file()


def test_due_words_open_as_cards(window):
    window.switch_tab(9)
    v = window.view_training
    w = v.words[0]
    v.learned.data[w.ar] = {"right": 1, "wrong": 0, "box": 1, "due": "2020-01-01"}
    v._update_state()
    assert v.btn_due.isEnabled()
    v.open_due()
    assert v.stack == [w]
    v._flip(True)
    v._judge(True)
    assert v.learned.data[w.ar]["box"] == 2 and not v.btn_due.isEnabled()


@pytest.mark.parametrize("method", ["spell", "dictation"])
def test_spelling(window, method):
    window.switch_tab(9)
    v = window.view_training
    v.show_method(method)
    v.writer.ms = 20
    w = v.spell_words[0]
    v.type_letter("ء" if v.speller.expected != "ء" else "ب")
    for c in Speller(w.ar).letters:
        v.type_letter(c)
    assert wait(lambda: v.btn_next.isVisible())
    assert v.wrong == [w] and v.learned.data[w.ar]["wrong"] == 1
    v._next_spelling()
    assert v.spell_pos == 1


def test_pairs(window):
    window.switch_tab(9)
    v = window.view_training
    v.show_method("pairs")
    a, b = list(v.pairs)[:2]
    v.choose("de", a)
    v.choose("ar", b)
    assert v.misses == 1
    for k in list(v.pairs):
        v.choose("ar", k)
        v.choose("de", k)
    assert not v.open_pairs


def test_list_can_be_covered(window):
    window.switch_tab(9)
    v = window.view_training
    v.show_method("list")
    v.cover("de")
    assert all(lb.isHidden() == (side == "de") for side, lb, _ in v.cells)


def test_import_shows_own_words(window, tmp_path):
    f = tmp_path / "w.txt"
    f.write_text("قَلَم | qalam | Stift", encoding="utf-8")
    v = window.view_training
    assert v.import_words(f) == (1, [])
    assert v.topic().id == "own" and v.words[0].de == "Stift"
    f.write_bytes("قلم | q | Stift".encode("utf-16"))
    assert v.import_words(f)[0] == 0
