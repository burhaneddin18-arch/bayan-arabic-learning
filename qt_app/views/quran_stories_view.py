"""View 9: the 30 Quran stories. Choose in a carousel, read along with the voice, then practise."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QEvent, QPoint, QRect, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from app.arabic import sounds
from app.learning import LearningStore, OwnWords, Timings
from app.models import ProgressUpdateRequest
from app.template_store import TemplateStore
from qt_app.audio_engine import OfflineAudioEngine
from qt_app.quran_visual_novel_stage import QuranVisualNovelCanvas
from qt_app.quran_word_popover import QuranWordPopover
from qt_app.story_widgets import StoryCarousel, StoryText
from qt_app.views.training_view import TrainingView, button, label

CHOOSE, READ, PRACTISE = range(3)
PACES = (("words", "Wort für Wort", "كلمة كلمة"), ("slow", "Langsam", "ببطء"), ("normal", "Normal", "عاديّ"))
WORD_PAUSE_TICKS = 12  # half a second to repeat a word aloud


class QuranStoriesView(QWidget):
    progress_changed = Signal()

    def __init__(self, store: TemplateStore, audio: OfflineAudioEngine, parent: QWidget | None = None, *,
                 learned: LearningStore | None = None, own: OwnWords | None = None) -> None:
        super().__init__(parent)
        self.store, self.audio = store, audio
        self.lang, self.pace = "de", "slow"
        self._stories: list[dict[str, Any]] = store.get_quran_stories().get("stories", [])
        self._current: dict[str, Any] | None = self._stories[0] if self._stories else None
        self._scene_idx, self._hl_word_idx = 0, -1
        self._auto_movie, self._single, self._quiet = False, False, 0

        self.word_popover = QuranWordPopover()
        self._hl_timer = QTimer(self)
        self._hl_timer.setInterval(40)
        self._hl_timer.timeout.connect(self._tick)
        self._next_timer = QTimer(self)  # pause between two scenes
        self._next_timer.setSingleShot(True)
        self._next_timer.setInterval(900)
        self._next_timer.timeout.connect(self._advance_auto_movie)

        self.trainer = TrainingView(store, audio, learned=learned, own=own, embedded=True)
        self.trainer.progress_changed.connect(self.progress_changed)
        self.stack = QStackedWidget()
        self.stack.addWidget(self._build_choose())
        self.stack.addWidget(self._build_read())
        self.stack.addWidget(self._build_practise())
        self.stack.currentChanged.connect(lambda _i: self.word_popover.hide())
        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 14, 18, 14)
        outer.addWidget(self.stack)
        self._texts()
        self._filter()
        self._render_current_scene()

    def t(self, de: str, ar: str) -> str:
        return ar if self.lang == "ar" else de

    # ------------------------------------------------------------------ pages
    def _build_choose(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)
        head = QHBoxLayout()
        self.lbl_title = label("", "h1")
        self.lbl_title.setWordWrap(False)
        self.lbl_done = label("", "muted")
        self.lbl_done.setWordWrap(False)
        self.cmb_cat = QComboBox()
        self.cmb_cat.setMinimumWidth(230)
        self.cmb_cat.currentIndexChanged.connect(self._filter)
        self.inp_search = QLineEdit()
        self.inp_search.setMaximumWidth(260)
        self.inp_search.textChanged.connect(self._filter)
        head.addWidget(self.lbl_title)
        head.addSpacing(10)
        head.addWidget(self.lbl_done)
        head.addStretch()
        head.addWidget(self.cmb_cat)
        head.addWidget(self.inp_search)
        lay.addLayout(head)
        self.carousel = StoryCarousel()
        self.carousel.current_changed.connect(self._card_changed)
        self.carousel.opened.connect(lambda _i: self.open_story())
        lay.addWidget(self.carousel, 1)
        self.lbl_moral = label("", "h3", center=True)
        self.lbl_moral.setMinimumHeight(40)
        lay.addWidget(self.lbl_moral)
        row = QHBoxLayout()
        self.btn_back = button("◀", lambda: self.carousel.go(self.carousel.index - 1))
        self.btn_forward = button("▶", lambda: self.carousel.go(self.carousel.index + 1))
        self.btn_open = button("", self.open_story, "primaryBtn")
        self.btn_train = button("", self.practise, "tealBtn")
        row.addStretch()
        for w in (self.btn_back, self.btn_open, self.btn_train, self.btn_forward):
            row.addWidget(w)
        row.addStretch()
        lay.addLayout(row)
        self.lbl_note = label("", "muted", center=True)
        lay.addWidget(self.lbl_note)
        return page

    def _build_read(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)
        head = QHBoxLayout()
        self.btn_stories = button("", self.choose)
        self.lbl_story = label("", "h2")
        self.btn_mark_read = button("", self._toggle_mark_read)
        self.btn_practise = button("", self.practise, "tealBtn")
        head.addWidget(self.btn_stories)
        head.addWidget(self.lbl_story, 1)
        head.addWidget(self.btn_mark_read)
        head.addWidget(self.btn_practise)
        lay.addLayout(head)

        middle = QHBoxLayout()
        middle.setSpacing(14)
        self.vn_canvas = QuranVisualNovelCanvas()
        self.vn_canvas.show_veil = False
        middle.addWidget(self.vn_canvas, 5)
        card = QFrame()
        card.setProperty("class", "card")
        side = QVBoxLayout(card)
        side.setContentsMargins(18, 14, 18, 14)
        side.setSpacing(8)
        self.lbl_scene = label("", "badgeCedar")
        self.lbl_scene.setWordWrap(False)
        side.addWidget(self.lbl_scene, 0, Qt.AlignmentFlag.AlignLeft)
        self.text = StoryText()
        self.text.hovered.connect(self._hover)
        self.text.clicked.connect(self._say_word)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setWidget(self.text)
        self.scroll.viewport().installEventFilter(self)
        side.addWidget(self.scroll, 1)
        self.lbl_scene_de = label("", "h2")
        side.addWidget(self.lbl_scene_de)
        self.lbl_hint = label("", "muted")
        side.addWidget(self.lbl_hint)
        middle.addWidget(card, 7)
        lay.addLayout(middle, 1)

        bar = QHBoxLayout()
        bar.setSpacing(6)
        self.btn_prev_scene = button("◀", lambda: self.step_scene(-1))
        self.btn_play = button("", self.toggle_reading, "primaryBtn")
        self.btn_next_scene = button("▶", lambda: self.step_scene(1))
        bar.addWidget(self.btn_prev_scene)
        bar.addWidget(self.btn_play)
        bar.addWidget(self.btn_next_scene)
        bar.addSpacing(10)
        self.scene_buttons = [button(str(i + 1), lambda i=i: self.jump_to_scene(i, auto_play=True), "pillBtn")
                              for i in range(max((len(s["scenes"]) for s in self._stories), default=0))]
        for b in self.scene_buttons:
            bar.addWidget(b)
        bar.addStretch()
        self.pace_buttons: dict[str, QPushButton] = {}
        for key, *_ in PACES:
            self.pace_buttons[key] = button("", lambda k=key: self.set_pace(k), "pillBtn")
            bar.addWidget(self.pace_buttons[key])
        bar.addSpacing(10)
        self.chk_latin, self.chk_de = QCheckBox(), QCheckBox()
        self.chk_latin.setChecked(True)
        self.chk_de.setChecked(True)
        self.chk_latin.toggled.connect(self.text.set_latin)
        self.chk_de.toggled.connect(self.lbl_scene_de.setVisible)
        bar.addWidget(self.chk_latin)
        bar.addWidget(self.chk_de)
        lay.addLayout(bar)
        return page

    def _build_practise(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        head = QHBoxLayout()
        self.btn_stories2 = button("", self.choose)
        self.btn_reread = button("", self.open_story)
        self.lbl_practise = label("", "h2")
        head.addWidget(self.btn_stories2)
        head.addWidget(self.btn_reread)
        head.addWidget(self.lbl_practise, 1)
        lay.addLayout(head)
        lay.addWidget(self.trainer, 1)
        return page

    # ------------------------------------------------------------------ language, theme, data
    def _texts(self) -> None:
        self.lbl_title.setText(self.t("Koran-Geschichten", "قصص القرآن"))
        self.inp_search.setPlaceholderText(self.t("Prophet oder Sura suchen", "ابحث عن نبيّ أو سورة"))
        self.btn_open.setText(self.t("Geschichte vorlesen", "اقرأ القصّة"))
        self.btn_train.setText(self.t("Üben", "تدرّب"))
        self.lbl_note.setText(self.t("Die Geschichten sind einfache Nacherzählungen, nicht der Wortlaut des Korans.",
                                     "القصص مرويّة بلغة سهلة، وليست نصّ القرآن الكريم."))
        for b in (self.btn_stories, self.btn_stories2):
            b.setText(self.t("Alle Geschichten", "كلّ القصص"))
        self.btn_practise.setText(self.t("Üben", "تدرّب"))
        self.btn_reread.setText(self.t("Noch einmal vorlesen", "أعد القراءة"))
        self.lbl_hint.setText(self.t("Maus auf ein Wort: Bedeutung und Erklärung. Klick: langsam anhören.",
                                     "ضع المؤشّر على كلمة لترى معناها، وانقر لسماعها."))
        self.chk_latin.setText(self.t("Umschrift", "اللفظ"))
        self.chk_de.setText(self.t("Deutsch", "الألمانيّة"))
        for key, de, ar in PACES:
            self.pace_buttons[key].setText(self.t(de, ar))
        self.set_pace(self.pace)
        keep = self.cmb_cat.currentData()
        self.cmb_cat.blockSignals(True)
        self.cmb_cat.clear()
        self.cmb_cat.addItem(self.t("Alle Themen", "كلّ المواضيع"), "")
        for de, ar in dict.fromkeys((s["category_de"], s["category_ar"]) for s in self._stories):
            self.cmb_cat.addItem(self.t(de, ar), de)
        self.cmb_cat.setCurrentIndex(max(0, self.cmb_cat.findData(keep)))
        self.cmb_cat.blockSignals(False)

    def set_language(self, lang: str) -> None:
        self.lang = self.carousel.lang = self.word_popover.lang = lang
        self.trainer.set_language(lang)
        self._texts()
        self._filter()
        self._render_current_scene()

    def set_theme(self, theme: str) -> None:
        for w in (self.carousel, self.text, self.word_popover, self.trainer):
            w.set_theme(theme)

    def refresh(self) -> None:
        self._stories = self.store.get_quran_stories().get("stories", [])
        keep = self._current["id"] if self._current else ""
        self._current = next((s for s in self._stories if s["id"] == keep), None)
        self.trainer.refresh()
        self._filter()
        self._render_current_scene()

    def hideEvent(self, event) -> None:  # noqa: N802
        if isValid(self.word_popover):  # gone already when the app closes
            self.word_popover.hide()
            self.stop_narration()
        super().hideEvent(event)

    def eventFilter(self, watched, event) -> bool:  # noqa: N802
        if event.type() == QEvent.Type.Resize:
            self.text.set_room(event.size().height())
        return super().eventFilter(watched, event)

    def changeEvent(self, event) -> None:  # noqa: N802
        if event.type() == QEvent.Type.ActivationChange and not self.isActiveWindow():
            if isValid(self.word_popover):
                self.word_popover.hide()
        super().changeEvent(event)

    # ------------------------------------------------------------------ choose
    def _completed(self) -> set[str]:
        return set(self.store.get_progress().get("completed_quran_stories", []))

    def _filter(self, *_args) -> None:
        q, cat = self.inp_search.text().strip().lower(), self.cmb_cat.currentData() or ""
        found = [s for s in self._stories if (not cat or s["category_de"] == cat)
                 and q in f"{s['title_de']} {s['title_ar']} {s['surah_ref']}".lower()]
        self.carousel.done = self._completed()
        self.carousel.set_stories(found, self._current["id"] if self._current else "")
        self.lbl_done.setText(self.t(f"{len(self.carousel.done)} von {len(self._stories)} gelernt",
                                     f"{len(self.carousel.done)} / {len(self._stories)}"))

    def _card_changed(self, index: int) -> None:
        found = self.carousel.stories
        for b in (self.btn_open, self.btn_train):
            b.setEnabled(bool(found))
        self.btn_back.setEnabled(index > 0)
        self.btn_forward.setEnabled(index < len(found) - 1)
        if found:
            s = found[index]
            self.lbl_moral.setText(self.t(s["moral_de"], s["moral_ar"]))
            if s is not self._current:
                self._current, self._scene_idx = s, 0
        else:
            self.lbl_moral.setText(self.t("Keine Geschichte gefunden.", "لا توجد قصّة."))

    def choose(self) -> None:
        self.stop_narration()
        self._filter()
        self.stack.setCurrentIndex(CHOOSE)
        self.carousel.setFocus()

    def select_story(self, story_id: str) -> None:
        """Show a story from its beginning, without reading it."""
        found = next((s for s in self._stories if s["id"] == story_id), None)
        if found:
            self.stop_narration()
            self._current, self._scene_idx = found, 0
            self._render_current_scene()
            self.stack.setCurrentIndex(READ)

    def open_story(self) -> None:
        if self._current:
            self.select_story(self._current["id"])
            self.play_auto_movie()

    def practise(self) -> None:
        if self._current:
            self.stop_narration()
            title = self._current["title_ar" if self.lang == "ar" else "title_de"]
            self.lbl_practise.setText(self.t(f"Üben: {title}", f"تدريب: {title}"))
            self.stack.setCurrentIndex(PRACTISE)
            self.trainer.open_topic(f"q:{self._current['id']}")

    # ------------------------------------------------------------------ scenes
    def _scene(self) -> dict[str, Any]:
        return self._current["scenes"][self._scene_idx]

    def _render_current_scene(self) -> None:
        if not self._current:
            return
        self.word_popover.hide()
        s, sc = self._current, self._scene()
        count = len(s["scenes"])
        self.vn_canvas.set_scene(sc.get("backdrop", ""), sc.get("ambient_fx", ""), self._scene_idx, count)
        self.lbl_story.setText(self.t(f"{s['title_de']}  ·  {s['surah_ref']}", f"{s['title_ar']}  ·  {s['surah_ref']}"))
        self.lbl_scene.setText(self.t(f"Szene {self._scene_idx + 1} von {count}", f"المشهد {self._scene_idx + 1} / {count}"))
        self.text.set_words(sc["words"])
        self.scroll.verticalScrollBar().setValue(0)
        self.lbl_scene_de.setText(sc["de"])
        self.btn_prev_scene.setEnabled(self._scene_idx > 0)
        self.btn_next_scene.setEnabled(self._scene_idx < count - 1)
        for i, b in enumerate(self.scene_buttons):
            b.setVisible(i < count)
            self._set_active(b, i == self._scene_idx)
        self._update_read_button()

    @staticmethod
    def _set_active(b: QPushButton, on: bool) -> None:
        b.setProperty("active", "true" if on else "false")
        b.style().unpolish(b)
        b.style().polish(b)

    def step_scene(self, by: int) -> None:
        """Arrow keys and arrow buttons: next card or next scene."""
        if self.stack.currentIndex() == CHOOSE:
            self.carousel.go(self.carousel.index + by)
        elif self.stack.currentIndex() == READ:
            self.jump_to_scene(self._scene_idx + by, auto_play=self.is_reading())

    def jump_to_scene(self, index: int, *, auto_play: bool = False) -> None:
        if self._current and 0 <= index < len(self._current["scenes"]):
            self.stop_narration()
            self._scene_idx = index
            self._render_current_scene()
            if auto_play:
                self.play_auto_movie()

    def space_key(self) -> None:
        if self.stack.currentIndex() == CHOOSE:
            self.open_story()
        elif self.stack.currentIndex() == READ:
            self.toggle_reading()

    # ------------------------------------------------------------------ reading aloud
    def set_pace(self, pace: str) -> None:
        again = self.is_reading() and pace != self.pace
        self.pace = pace
        for key, b in self.pace_buttons.items():
            self._set_active(b, key == pace)
        if again:
            self.play_auto_movie()

    def is_reading(self) -> bool:
        return (self._hl_timer.isActive() and not self._single) or self._next_timer.isActive()

    def toggle_reading(self) -> None:
        if self.is_reading():
            self.stop_narration()
        else:
            self.play_auto_movie()

    def play_auto_movie(self) -> None:
        """Read from the current scene to the end of the story."""
        self.play_current_scene(auto_movie=True)

    def play_current_scene(self, *, auto_movie: bool = False) -> None:
        if not self._current:
            return
        self.stop_narration()
        self._auto_movie = auto_movie
        self.text.write(0, 0.0)
        self.vn_canvas.set_speaking(True)
        self._play_button(True)
        if self.pace == "words":
            self._speak_next_word()
        else:
            self.audio.play_arabic(self._scene()["ar"], slow=self.pace == "slow")
        self._hl_timer.start()

    def _speak_next_word(self) -> bool:
        """Word for word: the next word that has a sound, False at the end of the scene."""
        words = self.text.words
        i = self._hl_word_idx + 1
        while i < len(words) and not sounds(words[i]["ar"]):
            i += 1
        if i >= len(words):
            return False
        self._hl_word_idx, self._quiet = i, 0
        self.audio.play_word(words[i]["ar"], sentence=self._scene()["ar"], index=i, slow=True)
        return True

    def _tick(self) -> None:
        if self._single:
            if not self.audio.is_speaking():
                self._hl_timer.stop()
                self._single = False
                self.text.write_all()
            return
        if self.pace == "words":
            if self.audio.is_speaking():
                self.text.write(self._hl_word_idx, self.audio.progress())
                self._follow()
                return
            self.text.write(self._hl_word_idx, 1.0)
            self._quiet += 1
            if self._quiet < WORD_PAUSE_TICKS or self._speak_next_word():
                return
        elif self.audio.is_speaking():
            self._write_sentence()
            return
        self._scene_finished()

    def _write_sentence(self) -> None:
        entry = self.audio.current_timing(self._scene()["ar"])
        if entry:
            ms = self.audio.position_ms()
            i = Timings.word_at(entry, ms)
            if i < 0:
                return
            start, end = entry["words"][i]
            part = (ms - start) / max(1, end - start)
        else:  # no word times: spread the text evenly over the voice
            at = self.audio.progress() * len(self.text.words)
            i = min(int(at), len(self.text.words) - 1)
            part = at - i
        self._hl_word_idx = i
        self.text.write(i, part)
        self._follow()

    def _follow(self) -> None:
        r = self.text.word_rect(self._hl_word_idx)
        self.scroll.ensureVisible(r.center().x(), r.center().y(), 0, r.height())

    def _scene_finished(self) -> None:
        self._hl_timer.stop()
        self.vn_canvas.set_speaking(False)
        self.text.write_all()
        if self._auto_movie and self._scene_idx + 1 < len(self._current["scenes"]):
            self._next_timer.start()
        else:
            self._auto_movie = False
            self._play_button(False)

    def _advance_auto_movie(self) -> None:
        if self._auto_movie:
            self._scene_idx += 1
            self._render_current_scene()
            self.play_current_scene(auto_movie=True)

    def stop_narration(self) -> None:
        self._hl_timer.stop()
        self._next_timer.stop()
        self.audio.stop_speaking()
        self._auto_movie, self._single, self._hl_word_idx = False, False, -1
        self.vn_canvas.set_speaking(False)
        self.text.write_all()
        self._play_button(False)

    def _play_button(self, reading: bool) -> None:
        self.btn_play.setText(self.t("Anhalten", "إيقاف") if reading else self.t("Vorlesen", "اقرأ"))

    # ------------------------------------------------------------------ single words
    def _hover(self, index: int) -> None:
        if index < 0:
            self.word_popover.hide()
            return
        r = self.text.word_rect(index)
        win = self.window()
        self.word_popover.show_for_word(
            self.text.words[index],
            QRect(self.text.mapToGlobal(r.topLeft()), r.size()),
            QRect(win.mapToGlobal(QPoint(0, 0)), win.size()),
        )

    def _say_word(self, index: int) -> None:
        word = self.text.words[index]["ar"]
        if sounds(word):
            self.stop_narration()
            self._single = True
            self.text.active = index
            self.audio.play_word(word, sentence=self._scene()["ar"], index=index, slow=True)
            self._hl_timer.start()

    # ------------------------------------------------------------------ progress
    def _toggle_mark_read(self) -> None:
        if not self._current:
            return
        prog, done = self.store.get_progress(), self._completed()
        done ^= {self._current["id"]}
        self.store.save_progress(
            ProgressUpdateRequest(
                mastered_letters=prog.get("mastered_letters", []),
                mastered_words=prog.get("mastered_words", []),
                quiz_correct=prog.get("quiz_correct", 0),
                quiz_total=prog.get("quiz_total", 0),
                completed_quran_stories=sorted(done),
            )
        )
        self._update_read_button()
        self.progress_changed.emit()

    def _update_read_button(self) -> None:
        done = self._current["id"] in self._completed()
        self.btn_mark_read.setText(self.t("✓ Gelernt", "✓ تمّ") if done else self.t("Als gelernt markieren", "تحديد كمقروءة"))
