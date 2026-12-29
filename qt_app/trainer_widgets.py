"""Painted building blocks of the trainer: slow word writer, writing pad with check, loudness curve."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPainterPath, QPen, QPolygonF, QTextLayout, QTransform
from PySide6.QtWidgets import QSizePolicy, QWidget

from qt_app.fonts import ARABIC_FONT, load_fonts
from qt_app.theme import THEMES


def _font() -> QFont:
    load_fonts()
    f = QFont(ARABIC_FONT)
    f.setPixelSize(200)
    return f


def _fit(r: QRectF, target: QRectF) -> QTransform:
    s = min(target.width() / r.width(), target.height() / r.height(), target.height() / 130)
    t = QTransform()
    t.translate(target.center().x(), target.center().y())
    t.scale(s, s)
    t.translate(-r.center().x(), -r.center().y())
    return t


def _outline(word: str) -> tuple[QPainterPath, list[float]]:
    """Outline of a word at 200 px with its baseline at 0, and the x position of every character edge."""
    font = _font()
    p = QPainterPath()
    p.addText(0, 0, font, word)
    p.setFillRule(Qt.FillRule.WindingFill)  # otherwise gaps where letters overlap
    lay = QTextLayout(word, font)
    lay.beginLayout()
    line = lay.createLine()
    line.setLineWidth(1e6)
    lay.endLayout()
    xs = []
    for i in range(len(word) + 1):
        x = line.cursorToX(i)
        xs.append(x[0] if isinstance(x, tuple) else x)
    zero = min(xs)
    return p, [x - zero for x in xs]


def _place(p: QPainterPath, xs: list[float], t: QTransform) -> tuple[QPainterPath, list[tuple[float, float]]]:
    ranges = [sorted((t.map(QPointF(a, 0)).x(), t.map(QPointF(b, 0)).x())) for a, b in zip(xs, xs[1:])]
    shape = t.map(p)
    edge = shape.boundingRect()
    left, right = min(a for a, _ in ranges), max(b for _, b in ranges)
    for rng in ranges:  # swashes at the edge belong to the outermost letter
        if rng[0] == left:
            rng[0] = min(left, edge.left()) - 2
        if rng[1] == right:
            rng[1] = max(right, edge.right()) + 2
    return shape, [(a, b) for a, b in ranges]


def word_path(word: str, target: QRectF) -> tuple[QPainterPath, list[tuple[float, float]]]:
    """Outline of a word fitted into target and for every character its horizontal range in it."""
    p, xs = _outline(word)
    r = p.boundingRect()
    if r.isEmpty():
        return p, [(0.0, 0.0)] * len(word)
    return _place(p, xs, _fit(r, target))


def text_path(word: str, px: float) -> tuple[QPainterPath, list[tuple[float, float]], float]:
    """Outline at a fixed letter size, baseline and left edge at 0, with ranges and width."""
    p, xs = _outline(word)
    scale = px / 200
    if p.isEmpty():
        return p, [(0.0, 0.0)] * len(word), max(xs) * scale
    shape, ranges = _place(p, xs, QTransform.fromScale(scale, scale))
    return shape, ranges, max(xs) * scale


def paint_written(p: QPainter, shape: QPainterPath, ranges, state: float, color: str) -> None:
    """The first characters of a word from right to left; the last one only as far as it is written."""
    r = shape.boundingRect().adjusted(-3, -3, 3, 3)
    for i, (a, b) in enumerate(ranges):
        part = min(1.0, state - i)
        if part <= 0:
            break
        width = (b - a) * part
        p.save()
        p.setClipRect(QRectF(b - width, r.top(), width + 0.5, r.height()))
        p.fillPath(shape, QColor(color))
        p.restore()


class ThemedWidget(QWidget):
    def __init__(self, theme: str = "warm", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.colors = THEMES.get(theme, THEMES["warm"])

    def set_theme(self, theme: str) -> None:
        self.colors = THEMES.get(theme, THEMES["warm"])
        self.update()


class WordWriter(ThemedWidget):
    """Writes a word slowly, letter by letter, in joined script."""

    finished = Signal()
    letter = Signal(str)

    def __init__(self, word: str, theme: str = "warm", *, guide: bool = False, ms_per_letter: int = 800) -> None:
        super().__init__(theme)
        self.word, self.guide, self.ms = word, guide, ms_per_letter
        self.stops = [i for i, c in enumerate(word) if c.isalpha()]
        self.goal, self.state = 0, 0.0
        self.setFixedHeight(150)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._timer = QTimer(self)
        self._timer.setInterval(25)
        self._timer.timeout.connect(self._tick)

    def _limit(self) -> int:
        return len(self.word) if self.goal >= len(self.stops) else self.stops[self.goal]

    def write_to(self, goal: int) -> None:
        self.goal = min(goal, len(self.stops))
        if self.state < self._limit() and not self._timer.isActive():
            self._announce(int(self.state))
            self._timer.start()

    def write_all(self) -> None:
        self._timer.stop()
        self.state = 0.0
        self.write_to(len(self.stops))

    def _announce(self, i: int) -> None:
        if i < len(self.word) and self.word[i].isalpha():
            self.letter.emit(self.word[i])

    def _tick(self) -> None:
        before = int(self.state)
        i = min(before, len(self.word) - 1)
        self.state += self._timer.interval() / (self.ms if self.word[i].isalpha() else 90)
        if int(self.state) > before:
            self.state = float(int(self.state))
        if self.state >= self._limit():
            self.state = float(self._limit())
            self._timer.stop()
        elif int(self.state) > before:
            self._announce(int(self.state))
        self.update()
        if self.state >= len(self.word):
            self.finished.emit()

    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        shape, ranges = word_path(self.word, QRectF(self.rect()).adjusted(16, 6, -16, -22))
        if self.guide:
            p.fillPath(shape, QColor(self.colors["border"]))
        y = self.height() - 8
        for i in self.stops:  # one line per letter shows how many are missing
            a, b = ranges[i]
            key = "primary" if i == int(self.state) else "border_strong" if i >= self.state else "teal"
            p.setPen(QPen(QColor(self.colors[key]), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(a + 4, y), QPointF(max(a + 5, b - 4), y))
        paint_written(p, shape, ranges, self.state, self.colors["indigo"])


class WritingPad(ThemedWidget):
    """Trace a letter or word. The pad can show how it is written and checks the result."""

    changed = Signal()

    def __init__(self, theme: str = "warm", parent: QWidget | None = None) -> None:
        super().__init__(theme, parent)
        self._text = "ا"
        self.strokes: list[list[QPointF]] = []
        self._frame = QRectF()
        self._shown = 0.0
        self.setMinimumHeight(180)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self._timer = QTimer(self)
        self._timer.setInterval(30)
        self._timer.timeout.connect(self._tick)

    def set_letter(self, text: str) -> None:
        self._text = text
        self.clear_canvas()

    def clear_canvas(self) -> None:
        self._timer.stop()
        self._shown = 0.0
        self.strokes = []
        self._frame = self.shape_path().boundingRect()
        self.update()
        self.changed.emit()

    def demonstrate(self) -> None:
        self.clear_canvas()
        self._timer.start()

    def _tick(self) -> None:
        self._shown += 0.035
        if self._shown >= len(self._text):
            self._shown = float(len(self._text))
            self._timer.stop()
        self.update()

    def _area(self) -> QRectF:
        return QRectF(self.rect()).adjusted(40, 26, -40, -26)

    def shape_path(self) -> QPainterPath:
        return word_path(self._text, self._area())[0]

    def _scale(self) -> float:
        p = QPainterPath()
        p.addText(0, 0, _font(), self._text)
        return self.shape_path().boundingRect().height() / max(1.0, p.boundingRect().height())

    def _parts(self) -> list[QPainterPath]:
        parts = []
        for poly in self.shape_path().simplified().toSubpathPolygons():
            t = QPainterPath()
            t.addPolygon(poly)
            t.closeSubpath()
            parts.append(t)
        return parts

    def resizeEvent(self, event) -> None:  # noqa: N802
        new = self.shape_path().boundingRect()  # strokes stay on the letter when the pad changes its size
        old, self._frame = self._frame, new
        if self.strokes and not old.isEmpty() and not new.isEmpty():
            s = new.width() / old.width()
            self.strokes = [[new.center() + (q - old.center()) * s for q in st] for st in self.strokes]
        super().resizeEvent(event)

    @staticmethod
    def _pen(width: float, color) -> QPen:
        return QPen(QColor(color), width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

    def _paint_strokes(self, p: QPainter) -> None:
        for s in self.strokes:
            if len(s) == 1:
                p.drawPoint(s[0])
            else:
                p.drawPolyline(QPolygonF(s))

    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        p.setPen(QPen(QColor(self.colors["border_strong"]), 1.5, Qt.PenStyle.DashLine))
        p.setBrush(QColor(self.colors["surface"]))
        p.drawRoundedRect(r, 12, 12)
        shape, ranges = word_path(self._text, self._area())
        p.fillPath(shape, QColor(self.colors["border"]))
        if self._shown:
            paint_written(p, shape, ranges, self._shown, self.colors["primary"])
        p.setPen(self._pen(max(4.0, 9 * self._scale()), self.colors["indigo"]))
        self._paint_strokes(p)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            if self._shown:
                self.clear_canvas()
            self.strokes.append([event.position()])
            self.update()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self.strokes and event.buttons() & Qt.MouseButton.LeftButton:
            self.strokes[-1].append(event.position())
            self.update()

    def mouseReleaseEvent(self, _event) -> None:  # noqa: N802
        self.changed.emit()

    def _bits(self, paint) -> int:
        # width divisible by 4: otherwise every line ends with random filler bytes
        img = QImage((self.width() + 3) // 4 * 4, self.height(), QImage.Format.Format_Grayscale8)
        img.fill(0)
        p = QPainter(img)
        paint(p)
        p.end()
        return int.from_bytes(bytes(img.constBits()), "little")

    def rate(self) -> tuple[float, float]:
        """(share of the weakest part that is covered, share of the stroke that lies on the letter).

        Every part counts on its own, so that a forgotten dot is noticed.
        """
        if not self.strokes:
            return 0.0, 0.0

        def stroke(width: float):
            def paint(p: QPainter) -> None:
                p.setPen(self._pen(width, "white"))
                self._paint_strokes(p)
            return paint

        m = self._scale()
        wide, thin = self._bits(stroke(max(12, 30 * m))), self._bits(stroke(4))
        cover = 1.0
        for t in self._parts():
            area = self._bits(lambda p, t=t: p.fillPath(t, QColor("white")))
            if area:
                cover = min(cover, (area & wide).bit_count() / area.bit_count())

        def surroundings(p: QPainter) -> None:
            p.setPen(self._pen(max(16, 24 * m), "white"))
            p.setBrush(QColor("white"))
            p.drawPath(self.shape_path())

        near = self._bits(surroundings)
        return cover, (thin & near).bit_count() / max(1, thin.bit_count())

    def good(self) -> bool:
        cover, exact = self.rate()
        return cover >= 0.6 and exact >= 0.75

    def verdict(self, lang: str = "de") -> str:
        cover, exact = self.rate()
        if not self.strokes:
            return "تَتَبَّعِ الشَّكْلَ الرَّمَادِيَّ أَوَّلًا." if lang == "ar" else "Fahre zuerst die graue Form nach."
        if self.good():
            return "أَحْسَنْتَ! ✓" if lang == "ar" else "Gut geschrieben! ✓"
        if exact < 0.75:
            return "الخَطُّ بَعِيدٌ عَنِ الشَّكْلِ." if lang == "ar" else "Der Strich geht zu weit daneben. Versuch es noch einmal."
        return "يَنْقُصُ جُزْءٌ. اِنْتَبِهْ لِلنِّقَاطِ." if lang == "ar" else "Ein Teil fehlt noch. Achte auch auf Punkte und Vokalzeichen."


class CurveWidget(ThemedWidget):
    """Loudness of a recording, to compare length and stress."""

    def __init__(self, theme: str, color: str, empty: str) -> None:
        super().__init__(theme)
        self.color, self.empty = color, empty
        self.values: list[float] = []
        self.setMinimumHeight(84)

    def set_values(self, values: list[float]) -> None:
        self.values = values
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(self.colors["soft"]))
        p.drawRoundedRect(r, 10, 10)
        if not self.values:
            p.setPen(QColor(self.colors["muted"]))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, self.empty)
            return
        p.setBrush(QColor(self.colors[self.color]))
        step = (r.width() - 24) / len(self.values)
        for i, v in enumerate(self.values):
            h = max(2.0, v * (r.height() - 18))
            p.drawRoundedRect(QRectF(r.x() + 12 + i * step, r.center().y() - h / 2, max(1.0, step * 0.65), h), 1, 1)
