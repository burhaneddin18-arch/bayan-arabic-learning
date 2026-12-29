"""Reading aloud in step with the voice: chains sentences and marks the spoken word."""

from __future__ import annotations

import html

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtWidgets import QLabel
from shiboken6 import isValid

from app.learning import Timings


class SpeechPacer(QObject):
    """Emits timeout when the current utterance is over, however long it took.

    Has the same start/stop interface as the QTimer with a fixed interval that it replaces.
    """

    timeout = Signal()
    PAUSE_TICKS = 6  # about half a second between two sentences

    def __init__(self, audio, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.audio = audio
        self._quiet = 0
        self._timer = QTimer(self)
        self._timer.setInterval(80)
        self._timer.timeout.connect(self._tick)

    def start(self) -> None:
        self._quiet = 0
        self._timer.start()

    def stop(self) -> None:
        self._timer.stop()

    def isActive(self) -> bool:  # noqa: N802 - same name as in QTimer
        return self._timer.isActive()

    def _tick(self) -> None:
        self._quiet = 0 if self.audio.is_speaking() else self._quiet + 1
        if self._quiet >= self.PAUSE_TICKS:
            self._quiet = 0
            self.timeout.emit()


class WordMarker(QObject):
    """Marks the word being spoken inside a label."""

    def __init__(self, audio, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.audio = audio
        self._label: QLabel | None = None
        self._text = ""
        self._word = -1
        self._timer = QTimer(self)
        self._timer.setInterval(40)
        self._timer.timeout.connect(self._tick)

    def follow(self, label: QLabel, text: str) -> None:
        self.stop()
        if self.audio.current_timing(text):
            self._label, self._text, self._word = label, text, -1
            self._timer.start()

    def stop(self) -> None:
        self._timer.stop()
        if self._label is not None and isValid(self._label):
            self._label.setText(self._text)
        self._label = None

    def _tick(self) -> None:
        entry = self.audio.current_timing(self._text)
        if self._label is None or not isValid(self._label) or not entry or not self.audio.is_speaking():
            self.stop()
            return
        word = Timings.word_at(entry, self.audio.position_ms())
        if word != self._word:
            self._word = word
            self._label.setText(marked(self._text, word))


def marked(text: str, word: int) -> str:
    parts = [html.escape(w) for w in text.split()]
    if 0 <= word < len(parts):
        parts[word] = f'<span style="background-color:#FDE68A; color:#7C2D12;">{parts[word]}</span>'
    return " ".join(parts)
