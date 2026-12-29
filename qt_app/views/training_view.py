"""View 10: vocabulary trainer. One word pool, ten ways to practise it, spaced repetition for all of them."""

from __future__ import annotations

import hashlib
import random
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from app import learning
from app.learning import LearningStore, OwnWords, Question, Speller, Topic, Word
from qt_app.audio_engine import find_bundled_audio
from qt_app.i18n import resolve_media_path
from qt_app.recorder import CurveReader, WavRecorder
from qt_app.trainer_widgets import CurveWidget, WordWriter, WritingPad

CENTER = Qt.AlignmentFlag.AlignCenter
RECORDINGS_DIR = learning.DATA_DIR / "recordings"

METHODS = (
    ("cards", "Karten", "بطاقات"),
    ("list", "Liste", "قائمة"),
    ("flip", "Umdrehen", "اقلب"),
    ("pairs", "Paare", "أزواج"),
    ("spell", "Buchstabieren", "تهجئة"),
    ("dictation", "Diktat", "إملاء"),
    ("write", "Schreiben", "كتابة"),
    ("speak", "Sprechen", "نطق"),
    ("order", "Satz ordnen", "رتّب الجملة"),
    ("quiz", "Übung", "تمرين"),
)
PROMPTS = {
    "meaning": ("Was bedeutet dieses Wort?", "ما معنى هذه الكلمة؟"),
    "word": ("Welches Wort bedeutet das?", "أيّ كلمة لها هذا المعنى؟"),
    "hear_meaning": ("Hör zu. Was bedeutet das Wort?", "استمع. ما معنى الكلمة؟"),
    "hear_word": ("Hör zu. Welches Wort ist das?", "استمع. أيّ كلمة هذه؟"),
    "hear_image": ("Hör zu. Welches Bild passt?", "استمع. أيّ صورة مناسبة؟"),
    "image_word": ("Welches Wort passt zum Bild?", "أيّ كلمة تناسب الصورة؟"),
    "spelling": ("Wie wird das Wort richtig geschrieben?", "ما الكتابة الصحيحة؟"),
}


def button(text: str, action=None, kind: str = "secondaryBtn") -> QPushButton:
    b = QPushButton(text.replace("&", "&&"))
    b.setProperty("class", kind)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if action:
        b.clicked.connect(lambda _=False: action())
    return b


def label(text: str, kind: str = "", *, center: bool = False) -> QLabel:
    lb = QLabel(text)
    lb.setTextFormat(Qt.TextFormat.PlainText)
    lb.setWordWrap(True)
    if kind:
        lb.setProperty("class", kind)
    if center:
        lb.setAlignment(CENTER)
    return lb


def clear(layout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        if w := item.widget():
            w.hide()
            w.setParent(None)
            w.deleteLater()
        elif item.layout():
            clear(item.layout())


def picture(source: str, size: QSize) -> QLabel | None:
    path = resolve_media_path(source)
    pm = QPixmap(str(path)) if path else QPixmap()
    if pm.isNull():
        return None
    lb = QLabel()
    lb.setFixedSize(size)
    lb.setAlignment(CENTER)
    lb.setPixmap(pm.scaled(size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    return lb


class TrainingView(QWidget):
    """Topic on top, method below, then the exercise."""

    progress_changed = Signal()

    def __init__(self, store, audio, parent: QWidget | None = None, *, learned: LearningStore | None = None,
                 own: OwnWords | None = None, embedded: bool = False) -> None:
        super().__init__(parent)
        self.store, self.audio = store, audio
        self.learned = learned or LearningStore()
        self.own = own or OwnWords()
        self.lang, self.theme = "de", "warm"
        self.method, self.pos = "cards", 0
        self.words: list[Word] = []
        self.rng = random.Random()
        self.recorder = WavRecorder(self)
        self.recorder.finished.connect(self._recorded)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 14, 18, 14)
        outer.setSpacing(10)
        head = QHBoxLayout()
        self.lbl_title = label("", "h1")
        self.lbl_title.setWordWrap(False)
        head.addWidget(self.lbl_title)
        head.addStretch()
        self.btn_due = button("", self.open_due, "tealBtn")
        head.addWidget(self.btn_due)
        self.btn_import = button("", self._import)
        head.addWidget(self.btn_import)
        outer.addLayout(head)

        row = QHBoxLayout()
        self.cmb_topic = QComboBox()
        self.cmb_topic.setMinimumWidth(330)
        self.cmb_topic.setMaxVisibleItems(18)
        row.addWidget(self.cmb_topic)
        self.lbl_state = label("", "muted")
        self.lbl_state.setWordWrap(False)
        row.addWidget(self.lbl_state)
        row.addStretch()
        outer.addLayout(row)

        tabs = QHBoxLayout()
        tabs.setSpacing(6)
        self.method_buttons: dict[str, QPushButton] = {}
        self.sentences: list[tuple[str, str]] = []
        for key, *_ in METHODS:
            b = button("", lambda k=key: self.show_method(k), "pillBtn")
            self.method_buttons[key] = b
            tabs.addWidget(b)
        tabs.addStretch()
        outer.addLayout(tabs)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        outer.addWidget(self.scroll, 1)

        if embedded:  # the surrounding view chooses the topic
            outer.setContentsMargins(0, 8, 0, 0)
            for w in (self.lbl_title, self.btn_due, self.btn_import, self.cmb_topic):
                w.hide()
        self.cmb_topic.currentIndexChanged.connect(self._topic_changed)
        self.refresh()

    # ------------------------------------------------------------------ frame
    def t(self, de: str, ar: str) -> str:
        return ar if self.lang == "ar" else de

    def refresh(self) -> None:
        """Reads the words again, after a template update or an import."""
        self.topics = learning.build_topics(self.store.get_template(), self.store.get_level2_stories(),
                                            self.store.get_quran_stories(), self.own.load())
        self.all_words = [w for t in self.topics for w in t.words]
        self._fill_topics()

    def _fill_topics(self) -> None:
        current = self.cmb_topic.currentData()
        self.cmb_topic.blockSignals(True)
        self.cmb_topic.clear()
        for t in self.topics:
            self.cmb_topic.addItem(f"{self.t(t.de, t.ar)}  ({len(t.words)})", t.id)
        self.cmb_topic.setCurrentIndex(max(0, self.cmb_topic.findData(current)))
        self.cmb_topic.blockSignals(False)
        self.lbl_title.setText(self.t("Wörter-Training", "تدريب الكلمات"))
        self.btn_import.setText(self.t("Wörter importieren", "استيراد كلمات"))
        for key, de, ar in METHODS:
            self.method_buttons[key].setText(self.t(de, ar))
        self._topic_changed()

    def topic(self) -> Topic | None:
        return next((t for t in self.topics if t.id == self.cmb_topic.currentData()), None)

    def _topic_changed(self, *_args) -> None:
        t = self.topic()
        self.reviewing = False
        self.words, self.pos = list(t.words) if t else [], 0
        self._set_sentences(t.sentences if t else [])
        self.show_method(self.method, quiet=True)

    def open_topic(self, topic_id: str) -> None:
        self.cmb_topic.blockSignals(True)
        self.cmb_topic.setCurrentIndex(max(0, self.cmb_topic.findData(topic_id)))
        self.cmb_topic.blockSignals(False)
        self.method = "cards"
        self._topic_changed()

    def open_due(self) -> None:
        """All words that are due today, from every topic."""
        due = self.learned.due(self.all_words)
        if due:
            self.words, self.pos, self.reviewing = due[:20], 0, True
            self._set_sentences([])
            self.show_method("flip")

    def _set_sentences(self, sentences: list[tuple[str, str]]) -> None:
        self.sentences, self.sentence_pos = sentences, 0
        self.method_buttons["order"].setVisible(bool(sentences))
        if not sentences and self.method == "order":
            self.method = "cards"

    def set_language(self, lang: str) -> None:
        if lang != self.lang:
            self.lang = lang
            self._fill_topics()

    def set_theme(self, theme: str) -> None:
        if theme != self.theme:
            self.theme = theme
            self.show_method(self.method, quiet=True)

    def _update_state(self) -> None:
        safe = sum(self.learned.safe(w.ar) for w in self.words)
        prefix = self.t("Heutige Wiederholung: ", "مراجعة اليوم: ") if self.reviewing else ""
        self.lbl_state.setText(prefix + self.t(f"{safe} von {len(self.words)} Wörtern sicher", f"أتقنت {safe} من {len(self.words)}"))
        n = len(self.learned.due(self.all_words))
        self.btn_due.setText(self.t(f"Heute wiederholen: {n}", f"مراجعة اليوم: {n}"))
        self.btn_due.setEnabled(n > 0)

    def show_method(self, method: str, *, quiet: bool = False) -> None:
        self.recorder.cancel()
        if self.isVisible():
            self.audio.stop_speaking()
        self.learned.save()
        self.method = method
        for key, b in self.method_buttons.items():
            b.setProperty("active", "true" if key == method else "false")
            b.style().unpolish(b)
            b.style().polish(b)
        self._update_state()
        page = QWidget()
        self.body = QVBoxLayout(page)
        self.body.setContentsMargins(0, 4, 10, 8)
        self.body.setSpacing(12)
        self.scroll.setWidget(page)
        if self.words:
            self.pos = min(self.pos, len(self.words) - 1)
            getattr(self, f"_show_{method}")()
            if not quiet and method in ("cards", "write", "speak"):
                self.say(self.words[self.pos])

    def hideEvent(self, event) -> None:  # noqa: N802
        self.recorder.cancel()
        self.audio.stop_speaking()
        self.learned.save()
        super().hideEvent(event)

    # ---------------------------------------------------------------- helpers
    def say(self, w: Word) -> None:
        self.audio.play_word(w.ar, w.audio, w.sentence, w.index)

    def answer(self, w: Word, good: bool) -> None:
        self.learned.answer(w.ar, good)
        self._update_state()
        self.progress_changed.emit()

    def card(self, parent_layout=None) -> QVBoxLayout:
        f = QFrame()
        f.setProperty("class", "card")
        lay = QVBoxLayout(f)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(10)
        (parent_layout or self.body).addWidget(f)
        return lay

    def big(self, w: Word) -> QLabel:
        lb = label(w.ar, "arabicWordBig", center=True)
        lb.setMinimumHeight(96)
        return lb

    def listen_button(self, w: Word) -> QPushButton:
        b = button(self.t("🔊 Anhören", "🔊 استمع"), lambda: self.say(w))
        b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        return b

    def centered(self, lay, *widgets) -> None:
        row = QHBoxLayout()
        row.addStretch()
        for w in widgets:
            row.addWidget(w)
        row.addStretch()
        lay.addLayout(row)

    def add_picture(self, lay, w: Word, size: QSize = QSize(330, 220)) -> bool:
        pic = picture(w.image, size) if w.image else None
        if pic:
            lay.addWidget(pic, 0, CENTER)
        return pic is not None

    def pager(self, lay) -> None:
        row = QHBoxLayout()
        back = button(self.t("Voriges", "السابق"), lambda: self.step(-1))
        back.setEnabled(self.pos > 0)
        row.addWidget(back)
        row.addWidget(label(self.t(f"{self.pos + 1} von {len(self.words)}", f"{self.pos + 1} / {len(self.words)}"), "muted", center=True), 1)
        last = self.pos == len(self.words) - 1
        row.addWidget(button(self.t("Zur Übung", "إلى التمرين") if last else self.t("Nächstes", "التالي"),
                             (lambda: self.show_method("quiz")) if last else (lambda: self.step(1)), "primaryBtn"))
        lay.addLayout(row)

    def step(self, by: int) -> None:
        self.pos = max(0, min(len(self.words) - 1, self.pos + by))
        self.show_method(self.method)

    def result(self, title: str, again, wrong: list[Word]) -> None:
        self.learned.save()
        clear(self.body)
        lay = self.card()
        lay.addWidget(label(title, "h1"))
        if wrong:
            lay.addWidget(label(self.t("Diese Wörter kommen morgen wieder dran. Klicke eines an, um es anzuhören:",
                                       "ستعود هذه الكلمات غدًا. انقر على كلمة لسماعها:"), "muted"))
            grid = QGridLayout()
            for i, w in enumerate(dict.fromkeys(wrong)):
                b = button(f"{w.ar}\n{w.de}", lambda w=w: self.say(w), "vowelTile")
                b.setStyleSheet("font-family: Amiri; font-size: 18px;")
                grid.addWidget(b, i // 4, i % 4)
            lay.addLayout(grid)
        self.centered(lay, button(self.t("Neue Runde", "جولة جديدة"), again, "primaryBtn"))
        self.body.addStretch()

    # ------------------------------------------------------------------ cards
    def _show_cards(self) -> None:
        w = self.words[self.pos]
        lay = self.card()
        self.add_picture(lay, w)
        lay.addWidget(self.big(w))
        if w.latin:
            lay.addWidget(label(w.latin, "h2", center=True))
        lay.addWidget(label(w.de, "h2", center=True))
        letters = QHBoxLayout()
        letters.setDirection(QHBoxLayout.Direction.RightToLeft if self.lang != "ar" else QHBoxLayout.Direction.LeftToRight)
        letters.addStretch()
        for c in learning.letters(w.ar):
            chip = label(c, "arabicSentence", center=True)
            chip.setMinimumWidth(38)
            letters.addWidget(chip)
        letters.addStretch()
        lay.addLayout(letters)
        if w.sentence:
            sentence = label(w.sentence, "arabicSentence", center=True)
            lay.addWidget(sentence)
            self.centered(lay, self.listen_button(w),
                          button(self.t("🔊 Ganzer Satz", "🔊 الجملة كاملة"), lambda: self.audio.play_arabic(w.sentence)))
        else:
            self.centered(lay, self.listen_button(w))
        self.pager(lay)
        self.body.addStretch()

    # ------------------------------------------------------------------- list
    def _show_list(self) -> None:
        row = QHBoxLayout()
        row.addWidget(label(self.t("Zum Abfragen verdecken:", "إخفاء للاختبار:"), "muted"))
        cover = QComboBox()
        cover.addItem(self.t("Nichts", "لا شيء"), "")
        cover.addItem(self.t("Bedeutung", "المعنى"), "de")
        cover.addItem(self.t("Wort", "الكلمة"), "ar")
        row.addWidget(cover)
        row.addStretch()
        self.body.addLayout(row)
        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(8)
        self.card().addLayout(grid)
        self.cells: list[tuple[str, QLabel, QPushButton]] = []
        for i, w in enumerate(self.words):
            pic = picture(w.image, QSize(84, 60)) if w.image else None
            if pic:
                grid.addWidget(pic, i, 0)
            for col, (text, kind, side) in enumerate(((w.ar, "arabicSentence", "ar"), (w.latin, "muted", "ar"), (w.de, "h3", "de")), 1):
                lb = label(text, kind)
                show = button(self.t("Zeigen", "إظهار"))
                show.hide()
                show.clicked.connect(lambda _=False, lb=lb, show=show: (show.hide(), lb.show()))
                grid.addWidget(lb, i, col)
                grid.addWidget(show, i, col, Qt.AlignmentFlag.AlignLeft)
                if text:
                    self.cells.append((side, lb, show))
            grid.addWidget(self.listen_button(w), i, 4)
        for col in (1, 2, 3):
            grid.setColumnStretch(col, 1)
        cover.currentIndexChanged.connect(lambda _i: self.cover(cover.currentData()))
        self.body.addStretch()

    def cover(self, side: str) -> None:
        for s, lb, show in self.cells:
            lb.setVisible(s != side)
            show.setVisible(s == side)

    # ------------------------------------------------------------------- flip
    def _show_flip(self) -> None:
        self.stack = list(self.words)
        self.rng.shuffle(self.stack)
        self.stack.sort(key=lambda w: -self.learned.weakness(w.ar))
        self.flip_pos, self.wrong = 0, []
        self._flip(False)

    def _flip(self, open_: bool) -> None:
        clear(self.body)
        if self.flip_pos == len(self.stack):
            n = len(self.stack)
            self.result(self.t(f"{n - len(self.wrong)} von {n} gewusst", f"عرفت {n - len(self.wrong)} من {n}"),
                        self._show_flip, self.wrong)
            return
        w = self.stack[self.flip_pos]
        lay = self.card()
        lay.addWidget(label(self.t(f"Karte {self.flip_pos + 1} von {len(self.stack)}", f"{self.flip_pos + 1} / {len(self.stack)}"), "muted"))
        lay.addWidget(self.big(w))
        if open_:
            self.add_picture(lay, w)
            if w.latin:
                lay.addWidget(label(w.latin, "h2", center=True))
            lay.addWidget(label(w.de, "h1", center=True))
            self.centered(lay, self.listen_button(w),
                          button(self.t("Gewusst", "عرفتها"), lambda: self._judge(True), "tealBtn"),
                          button(self.t("Noch nicht", "ليس بعد"), lambda: self._judge(False)))
            self.say(w)
        else:
            lay.addWidget(label(self.t("Überlege zuerst, was das Wort bedeutet.", "فكّر أوّلًا في معنى الكلمة."), "muted", center=True))
            self.centered(lay, button(self.t("Umdrehen", "اقلب"), lambda: self._flip(True), "primaryBtn"))
        self.body.addStretch()

    def _judge(self, good: bool) -> None:
        w = self.stack[self.flip_pos]
        self.answer(w, good)
        if not good:
            self.wrong.append(w)
        self.flip_pos += 1
        self._flip(False)

    # ------------------------------------------------------------------ pairs
    def _show_pairs(self) -> None:
        clear(self.body)
        self.pairs = {w.ar: w for w in learning.pick_pairs(self.words, self.all_words, self.rng)}
        self.open_pairs, self.misses, self.wrong = set(self.pairs), 0, []
        self.chosen: dict[str, str] = {}
        self.pair_buttons: dict[tuple[str, str], QPushButton] = {}
        self.message = label(self.t("Klicke auf eine Bedeutung und dann auf das passende Wort.",
                                    "انقر على المعنى ثمّ على الكلمة المناسبة."), "h3")
        lay = self.card()
        lay.addWidget(self.message)
        grid = QGridLayout()
        grid.setSpacing(12)
        for side, line in (("de", 0), ("ar", 2)):
            order = list(self.pairs)
            self.rng.shuffle(order)
            for i, key in enumerate(order):
                w = self.pairs[key]
                b = button(w.de if side == "de" else w.ar, lambda s=side, k=key: self.choose(s, k), "quizOption")
                b.setCheckable(True)
                b.setMinimumHeight(84)
                if side == "ar":
                    b.setStyleSheet("font-family: Amiri; font-size: 26px;")
                elif w.image and (path := resolve_media_path(w.image)):
                    b.setIcon(QIcon(str(path)))
                    b.setIconSize(QSize(96, 66))
                self.pair_buttons[side, key] = b
                grid.addWidget(b, line + i // 3, i % 3)
        lay.addLayout(grid)
        self.body.addStretch()

    def _mark(self, b: QPushButton, state: str) -> None:
        b.setProperty("state", state)
        b.style().unpolish(b)
        b.style().polish(b)

    def choose(self, side: str, key: str) -> None:
        if old := self.chosen.get(side):
            self.pair_buttons[side, old].setChecked(False)
            self._mark(self.pair_buttons[side, old], "")
        self.chosen[side] = key
        self.pair_buttons[side, key].setChecked(True)
        self._mark(self.pair_buttons[side, key], "correct")
        if len(self.chosen) < 2:
            return
        de, ar = self.chosen["de"], self.chosen["ar"]
        self.chosen = {}
        pair = self.pair_buttons["de", de], self.pair_buttons["ar", ar]
        for b in pair:
            b.setChecked(False)
        w = self.pairs[de]
        if de != ar:
            self.answer(w, False)
            self.misses += 1
            for b in pair:
                self._mark(b, "")
            self.message.setText(self.t("Das passt nicht zusammen. Versuch es noch einmal.", "غير متطابقتين. حاول مرّة أخرى."))
            return
        if w not in self.wrong:
            self.answer(w, True)
        self.open_pairs.discard(ar)
        for b in pair:
            b.setEnabled(False)
        self.say(w)
        self.message.setText(self.t("Richtig!", "صحيح!") + f"  \u2068{w.ar}\u2069  {w.latin}")
        if not self.open_pairs:
            self.learned.save()
            self.message.setText(self.t("Alle Paare gefunden, " + ("ohne Fehler!" if not self.misses else f"mit {self.misses} Fehlversuchen."),
                                        f"وجدت كلّ الأزواج. الأخطاء: {self.misses}"))
            self.centered(self.body, button(self.t("Neue Paare", "أزواج جديدة"), self._show_pairs, "primaryBtn"))

    # --------------------------------------------------- spelling, dictation
    def _show_spell(self) -> None:
        self._start_spelling(False)

    def _show_dictation(self) -> None:
        self._start_spelling(True)

    def _start_spelling(self, dictation: bool) -> None:
        self.dictation = dictation
        order = list(self.words)
        self.rng.shuffle(order)
        order.sort(key=lambda w: -self.learned.weakness(w.ar))
        self.spell_words, self.spell_pos, self.wrong = order[:8], 0, []
        self._spell()

    def _progress(self, lay, pos: int, count: int) -> None:
        bar = QProgressBar()
        bar.setRange(0, count)
        bar.setValue(pos)
        bar.setTextVisible(False)
        row = QHBoxLayout()
        row.addWidget(bar, 1)
        row.addWidget(label(f"{pos + 1} / {count}", "muted"))
        lay.addLayout(row)

    def _spell(self) -> None:
        clear(self.body)
        if self.spell_pos == len(self.spell_words):
            n = len(self.spell_words)
            self.result(self.t(f"{n - len(self.wrong)} von {n} Wörtern fehlerfrei", f"{n - len(self.wrong)} من {n} بلا أخطاء"),
                        lambda: self._start_spelling(self.dictation), self.wrong)
            return
        w = self.spell_words[self.spell_pos]
        self.speller = Speller(w.ar)
        lay = self.card()
        self._progress(lay, self.spell_pos, len(self.spell_words))
        if self.dictation:
            lay.addWidget(label(self.t("Hör zu und schreibe das Wort.", "استمع واكتب الكلمة."), "h2", center=True))
        else:
            self.add_picture(lay, w, QSize(230, 140))
            lay.addWidget(label("  ·  ".join(x for x in (w.latin, w.de) if x), "h2", center=True))
        self.writer = WordWriter(w.ar, self.theme, ms_per_letter=350)
        self.writer.finished.connect(self._spelled)
        lay.addWidget(self.writer)
        self.message = label(self.t("Klicke die Buchstaben der Reihe nach an oder nutze deine Tastatur. Vokalzeichen ergänzt das Programm.",
                                    "انقر على الحروف بالترتيب أو استعمل لوحة المفاتيح. يضيف البرنامج الحركات."), "muted", center=True)
        lay.addWidget(self.message)
        keys = list(self.speller.letters)
        if self.dictation:
            keys = list(learning.KEYBOARD)
        elif len(set(keys)) > 1:
            while keys == self.speller.letters:
                self.rng.shuffle(keys)
        columns = 12 if self.dictation else max(1, min(9, len(keys)))
        grid = QGridLayout()
        grid.setSpacing(6)
        self.keys: list[QPushButton] = []
        for i, c in enumerate(keys):
            b = button(c, None, "vowelTile")
            b.setStyleSheet("font-family: Amiri; font-size: 24px;")
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            b.setMinimumHeight(50)
            b.clicked.connect(lambda _=False, c=c, b=b: self.type_letter(c, b))
            col = i % columns
            grid.addWidget(b, i // columns, col if self.lang == "ar" else columns - 1 - col)
            self.keys.append(b)
        lay.addLayout(grid)
        self.btn_help = button(self.t("Buchstaben zeigen", "أظهر الحرف"), self._help)
        self.btn_help.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_next = button(self.t("Weiter", "التالي"), self._next_spelling, "primaryBtn")
        self.btn_next.hide()
        self.centered(lay, self.listen_button(w), self.btn_help, self.btn_next)
        self.body.addStretch()
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setFocus()
        if self.dictation:
            self.say(w)

    def type_letter(self, c: str, key: QPushButton | None = None) -> None:
        if self.speller.done:
            return
        if not self.speller.type(c):
            hint = self.speller.hint()
            self.message.setText(self.t("Das ist noch nicht der richtige Buchstabe." + (f" Gesucht ist: {hint}" if hint else ""),
                                        "ليس هذا الحرف الصحيح." + (f" الحرف: {self.speller.expected}" if hint else "")))
            return
        if not self.dictation:
            key = key or next((k for k in self.keys if k.isEnabled() and k.text() == c), None)
            if key:
                key.setEnabled(False)
        self.message.setText(self.t("Richtig", "صحيح") + f": {c}")
        self.writer.write_to(self.speller.pos)
        if self.speller.done:
            self.btn_help.setEnabled(False)
            for k in self.keys:
                k.setEnabled(False)

    def _help(self) -> None:
        if not self.speller.done:
            self.speller.errors += 1  # help counts as a mistake
            self.type_letter(self.speller.expected)

    def _spelled(self) -> None:
        w = self.spell_words[self.spell_pos]
        self.answer(w, not self.speller.errors)
        if self.speller.errors:
            self.wrong.append(w)
        first = self.t("Geschafft!", "أحسنت!") if self.speller.errors else self.t("Fehlerfrei!", "بلا أخطاء!")
        self.message.setText(f"{first}  \u2068{w.ar}\u2069  " + "  ·  ".join(x for x in (w.latin, w.de) if x))
        self.say(w)
        self.btn_next.show()
        self.btn_next.setFocus()

    def _next_spelling(self) -> None:
        self.spell_pos += 1
        self._spell()

    def keyPressEvent(self, event) -> None:  # noqa: N802
        typed = [c for c in event.text() if "\u0621" <= c <= "\u064a"]
        if self.method in ("spell", "dictation") and typed and not self.speller.done:
            for c in typed:
                self.type_letter(c)
            return
        super().keyPressEvent(event)

    # ---------------------------------------------------------------- writing
    def _show_write(self) -> None:
        w = self.words[self.pos]
        lay = self.card()
        lay.addWidget(label("  ·  ".join(x for x in (w.latin, w.de) if x), "h2", center=True))
        self.pad = WritingPad(self.theme)
        self.pad.setMinimumHeight(260)
        self.pad.set_letter(w.ar)
        self.message = label(self.t("Fahre das graue Wort mit der Maus oder dem Finger nach.", "تتبّع الكلمة الرماديّة."), "h3", center=True)
        check = button(self.t("Prüfen", "تحقّق"), self._check_writing, "primaryBtn")
        check.setEnabled(False)
        self.pad.changed.connect(lambda: check.setEnabled(bool(self.pad.strokes)))
        lay.addWidget(self.pad)
        lay.addWidget(self.message)
        self.centered(lay, self.listen_button(w), button(self.t("▶ Vorschreiben", "▶ أرني"), self.pad.demonstrate),
                      button(self.t("Löschen", "امسح"), self.pad.clear_canvas), check)
        self.pager(lay)
        self.body.addStretch()

    def _check_writing(self) -> None:
        self.message.setText(self.pad.verdict(self.lang))

    # --------------------------------------------------------------- speaking
    def recording_path(self, w: Word) -> Path:
        return RECORDINGS_DIR / f"{hashlib.sha1(w.ar.encode()).hexdigest()[:12]}.wav"

    def _show_speak(self) -> None:
        w = self.words[self.pos]
        lay = self.card()
        self.add_picture(lay, w, QSize(200, 120))
        lay.addWidget(self.big(w))
        lay.addWidget(label("  ·  ".join(x for x in (w.latin, w.de) if x), "h2", center=True))
        lay.addWidget(label(self.t("Original", "الأصل"), "h3"))
        self.curve_original = CurveWidget(self.theme, "teal", self.t("Klicke auf Anhören", "انقر على استمع"))
        lay.addWidget(self.curve_original)
        lay.addWidget(label(self.t("Deine Aufnahme", "تسجيلك"), "h3"))
        self.curve_own = CurveWidget(self.theme, "indigo", self.t("Noch keine Aufnahme", "لا يوجد تسجيل بعد"))
        lay.addWidget(self.curve_own)
        self.btn_record = button("", self._toggle_recording, "blueBtn")
        self.btn_own = button(self.t("▶ Meine Aufnahme", "▶ تسجيلي"), lambda: self.audio.play_file(self.recording_path(w), rate=1.0))
        self.message = label(self.t("Hör zuerst zu. Sprich dann nach und vergleiche Länge und Betonung.",
                                    "استمع أوّلًا، ثمّ كرّر وقارن الطول والنبر."), "muted", center=True)
        self.centered(lay, self.listen_button(w), self.btn_record, self.btn_own)
        lay.addWidget(self.message)
        self.pager(lay)
        self.body.addStretch()
        source = resolve_media_path(w.audio) or find_bundled_audio(w.ar)
        segment = None
        if not source and w.sentence and (found := self.audio.word_segment(w.sentence, w.index)):
            source, segment = found
        if source:
            self._load_curve(self.curve_original, source, segment)
        self._recording_state()

    @staticmethod
    def _load_curve(widget: CurveWidget, path: Path, segment=None) -> None:
        CurveReader(path, lambda values: widget.set_values(values) if isValid(widget) else None, segment)

    def _recording_state(self) -> None:
        on, path = self.recorder.running, self.recording_path(self.words[self.pos])
        self.btn_record.setText(self.t("■ Stopp", "■ إيقاف") if on else self.t("● Aufnehmen", "● سجّل"))
        self.btn_record.setProperty("recording", "true" if on else "false")
        self.btn_record.style().unpolish(self.btn_record)
        self.btn_record.style().polish(self.btn_record)
        self.btn_own.setEnabled(path.is_file() and not on)
        if path.is_file() and not on:
            self._load_curve(self.curve_own, path)

    def _toggle_recording(self) -> None:
        if self.recorder.running:
            self.recorder.stop()
            return
        self.audio.stop_speaking()
        self.audio.player.setSource("")  # Windows cannot overwrite a file that is still open
        problem = self.recorder.start(self.recording_path(self.words[self.pos]))
        texts = {"missing": self.t("Kein Mikrofon gefunden. Bitte ein Mikrofon anschließen.", "لم يُعثر على ميكروفون."),
                 "blocked": self.t("Das Mikrofon lässt sich nicht öffnen. Bitte die Erlaubnis im System prüfen.", "تعذّر فتح الميكروفون."),
                 "": self.t("Aufnahme läuft. Sprich jetzt und drücke danach auf Stopp.", "التسجيل جارٍ. تكلّم الآن ثمّ أوقف.")}
        self.message.setText(texts[problem])
        self._recording_state()

    def _recorded(self, saved: bool, reason: str) -> None:
        if self.method != "speak":
            return
        self._recording_state()
        self.message.setText({"": self.t("Gespeichert. Vergleiche beide Kurven.", "حُفظ التسجيل. قارن المنحنيين."),
                              "short": self.t("Die Aufnahme war zu kurz. Bitte noch einmal.", "التسجيل قصير جدًّا."),
                              "silent": self.t("Es war nichts zu hören. Bitte das Mikrofon prüfen.", "لم يُسمع شيء.")}[reason])

    # ------------------------------------------------------------------- quiz
    def _show_quiz(self) -> None:
        self.questions = learning.make_round(self.words, self.all_words, self.rng, weakness=self.learned.weakness)
        self.quiz_pos, self.wrong = 0, []
        self._ask()

    def _ask(self) -> None:
        clear(self.body)
        if self.quiz_pos == len(self.questions):
            n = len(self.questions)
            self.result(self.t(f"{n - len(self.wrong)} von {n} richtig", f"{n - len(self.wrong)} من {n} صحيحة"), self._show_quiz, self.wrong)
            return
        q: Question = self.questions[self.quiz_pos]
        w = q.word
        self.answered = False
        lay = self.card()
        self._progress(lay, self.quiz_pos, len(self.questions))
        lay.addWidget(label(self.t(*PROMPTS[q.kind]), "h2", center=True))
        if q.kind == "meaning":
            lay.addWidget(self.big(w))
        elif q.kind == "image_word":
            self.add_picture(lay, w)
        elif q.kind in ("word", "spelling"):
            lay.addWidget(label("  ·  ".join(x for x in (w.de, w.latin if q.kind == "spelling" else "") if x), "h1", center=True))
        if q.kind.startswith("hear"):
            self.centered(lay, self.listen_button(w))
            self.say(w)
        grid = QGridLayout()
        grid.setSpacing(10)
        self.option_buttons: dict[str, QPushButton] = {}
        for i, option in enumerate(q.options):
            image = resolve_media_path(q.images.get(option, ""))
            b = button("" if image else option, lambda o=option: self.reply(o), "quizOption")
            b.setMinimumHeight(130 if image else 64)
            b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            if image:
                b.setIcon(QIcon(str(image)))
                b.setIconSize(QSize(180, 116))
            elif option != w.de and q.kind not in ("meaning", "hear_meaning"):
                b.setStyleSheet("font-family: Amiri; font-size: 26px;")
            self.option_buttons[option] = b
            grid.addWidget(b, i // 2, i % 2)
        lay.addLayout(grid)
        self.message = label("", "h3", center=True)
        lay.addWidget(self.message)
        self.btn_next = button(self.t("Weiter", "التالي"), self._next_question, "primaryBtn")
        self.btn_next.hide()
        self.centered(lay, self.btn_next)
        self.body.addStretch()

    def reply(self, option: str) -> None:
        if self.answered:
            return
        self.answered = True
        q = self.questions[self.quiz_pos]
        good = option == q.right
        self.answer(q.word, good)
        self._mark(self.option_buttons[q.right], "correct")
        if not good:
            self._mark(self.option_buttons[option], "wrong")
            self.wrong.append(q.word)
        w = q.word
        self.message.setText((self.t("Richtig!", "صحيح!") if good else self.t("Leider falsch.", "للأسف خطأ."))
                             + f"  \u2068{w.ar}\u2069  " + "  ·  ".join(x for x in (w.latin, w.de) if x))
        self.say(w)
        self.btn_next.show()
        self.btn_next.setFocus()

    def _next_question(self) -> None:
        self.quiz_pos += 1
        self._ask()

    # -------------------------------------------------- put a sentence in order
    def _show_order(self) -> None:
        clear(self.body)
        if self.sentence_pos == len(self.sentences):
            self.sentence_pos = 0
            self.result(self.t("Alle Sätze geordnet", "رتّبت كلّ الجمل"), self._show_order, [])
            return
        ar, de = self.sentences[self.sentence_pos]
        self.order_words, self.placed, self.slips = ar.split(), 0, 0
        lay = self.card()
        self._progress(lay, self.sentence_pos, len(self.sentences))
        lay.addWidget(label(self.t("Klicke die Wörter in der richtigen Reihenfolge an.", "انقر على الكلمات بالترتيب الصحيح."), "muted", center=True))
        lay.addWidget(label(de, "h2", center=True))
        self.order_line = label("", "arabicWordBig", center=True)
        self.order_line.setStyleSheet("font-size: 30px;")
        self.order_line.setMinimumHeight(110)
        lay.addWidget(self.order_line)
        mixed = list(range(len(self.order_words)))
        self.rng.shuffle(mixed)
        grid = QGridLayout()
        grid.setSpacing(8)
        self.order_buttons: list[QPushButton] = []
        for k, i in enumerate(mixed):
            b = button(self.order_words[i].strip(".:،()"), None, "quizOption")
            b.clicked.connect(lambda _=False, b=b, i=i: self.place_word(i, b))
            b.setStyleSheet("font-family: Amiri; font-size: 23px;")
            b.setMinimumHeight(56)
            self.order_buttons.append(b)
            grid.addWidget(b, k // 6, 5 - k % 6)
        lay.addLayout(grid)
        self.message = label("", "h3", center=True)
        lay.addWidget(self.message)
        self.btn_next = button(self.t("Weiter", "التالي"), self._next_sentence, "primaryBtn")
        self.btn_next.hide()
        self.centered(lay, button(self.t("🔊 Satz anhören", "🔊 استمع"), lambda: self.audio.play_arabic(ar)), self.btn_next)
        self.body.addStretch()

    def place_word(self, index: int, b: QPushButton) -> None:
        if self.placed == len(self.order_words):
            return
        # The same word can occur twice; either button is right then.
        if self.order_words[index] != self.order_words[self.placed]:
            self.slips += 1
            self._mark(b, "wrong")
            QTimer.singleShot(500, lambda: isValid(b) and self._mark(b, ""))
            return
        b.setEnabled(False)
        self._mark(b, "correct")
        self.audio.play_word(self.order_words[self.placed].strip(".:،()"), sentence=self.sentences[self.sentence_pos][0], index=self.placed)
        self.placed += 1
        self.order_line.setText(" ".join(self.order_words[:self.placed]))
        if self.placed == len(self.order_words):
            self.message.setText(self.t("Richtig!" if not self.slips else f"Geschafft, mit {self.slips} Fehlversuchen.",
                                        "صحيح!" if not self.slips else f"أحسنت. الأخطاء: {self.slips}"))
            self.audio.play_arabic(self.sentences[self.sentence_pos][0])
            self.btn_next.show()
            self.btn_next.setFocus()

    def _next_sentence(self) -> None:
        self.sentence_pos += 1
        self._show_order()

    # ----------------------------------------------------------------- import
    def _import(self) -> None:
        name, _ = QFileDialog.getOpenFileName(self, self.t("Wortliste wählen", "اختر قائمة كلمات"), str(Path.home()), "Text (*.txt *.csv)")
        if name:
            count, problems = self.import_words(Path(name))
            text = self.t(f"{count} Wörter übernommen.", f"أُضيفت {count} كلمات.")
            if not count:
                text += self.t("\n\nAufbau einer Zeile:\nWort | Umschrift | Bedeutung | Bild | Ton", "\n\nالكلمة | اللفظ | المعنى | صورة | صوت")
            QMessageBox.information(self, self.t("Import", "استيراد"), "\n".join([text, *problems[:12]]))

    def import_words(self, file: Path) -> tuple[int, list[str]]:
        try:
            count, problems = self.own.import_file(file)
        except (OSError, UnicodeDecodeError):
            return 0, [self.t("Die Datei ist nicht lesbar. Bitte als UTF-8 speichern.", "تعذّرت قراءة الملفّ.")]
        self.refresh()
        if count:
            self.cmb_topic.setCurrentIndex(self.cmb_topic.findData("own"))
        return count, problems
