"""Painted parts of the Quran stories: carousel of story cards, and text that writes itself."""

from __future__ import annotations

import math
from collections import Counter
from typing import Any

from PySide6.QtCore import QEasingCurve, QPointF, QRect, QRectF, QSize, Qt, QVariantAnimation, Signal
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QSizePolicy

from qt_app.quran_visual_novel_stage import QuranVisualNovelCanvas
from qt_app.trainer_widgets import ThemedWidget, paint_written, text_path


class StoryCarousel(ThemedWidget):
    """Story cards side by side, the current one large in the middle."""

    current_changed = Signal(int)
    opened = Signal(int)
    CARD = QSize(400, 300)

    def __init__(self, parent=None) -> None:
        super().__init__("warm", parent)
        self.stories: list[dict[str, Any]] = []
        self.done: set[str] = set()
        self.lang, self.index = "de", 0
        self._shown = 0.0
        self._pictures: dict[str, QPixmap] = {}
        self._rarity: Counter[str] = Counter()
        self._wheel = 0
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(320)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._move)
        self.setMinimumHeight(330)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def set_stories(self, stories: list[dict[str, Any]], current: str = "") -> None:
        self.stories = stories
        if not self._rarity:
            self._rarity = Counter(b for s in stories for b in {c.get("backdrop") for c in s["scenes"]})
        self.index = next((i for i, s in enumerate(stories) if s["id"] == current), 0)
        self._anim.stop()
        self._shown = float(self.index)
        self.update()
        self.current_changed.emit(self.index)

    def go(self, index: int) -> None:
        if not self.stories:
            return
        self.index = max(0, min(len(self.stories) - 1, index))
        self._anim.stop()
        self._anim.setStartValue(self._shown)
        self._anim.setEndValue(float(self.index))
        self._anim.start()
        self.current_changed.emit(self.index)

    def _move(self, value) -> None:
        self._shown = float(value)
        self.update()

    def _picture(self, story: dict[str, Any]) -> QPixmap:
        """The world that is typical of this story and rare in the others."""
        if story["id"] not in self._pictures:
            here = Counter(c.get("backdrop") for c in story["scenes"])
            scene = max(story["scenes"], key=lambda c: here[c.get("backdrop")] / self._rarity[c.get("backdrop")])
            canvas = QuranVisualNovelCanvas()
            canvas.set_animating(False)
            canvas.show_veil = False
            canvas.set_show_narrator(False)
            canvas.resize(self.CARD * 2)
            canvas.set_scene(scene.get("backdrop", ""), scene.get("ambient_fx", ""), 0, 1)
            canvas._fade_in = 1.0
            pm = QPixmap(canvas.size())
            pm.fill(Qt.GlobalColor.transparent)
            canvas.render(pm)
            canvas.deleteLater()
            self._pictures[story["id"]] = pm
        return self._pictures[story["id"]]

    def _card_rect(self, i: int) -> QRectF:
        d = i - self._shown
        scale = min(1.5, (self.height() - 14) / self.CARD.height()) * (1 - 0.2 * min(abs(d), 3.0))
        w, h = self.CARD.width() * scale, self.CARD.height() * scale
        full = self.CARD.width() * min(1.5, (self.height() - 14) / self.CARD.height())
        x = self.width() / 2 + math.copysign(1 - 0.62 ** abs(d), d) * full * 1.75
        return QRectF(x - w / 2, (self.height() - h) / 2, w, h)

    def _order(self) -> list[int]:
        near = [i for i in range(len(self.stories)) if abs(i - self._shown) < 3.4]
        return sorted(near, key=lambda i: -abs(i - self._shown))

    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        for i in self._order():
            self._paint_card(p, self.stories[i], self._card_rect(i), abs(i - self._shown))

    def _paint_card(self, p: QPainter, story: dict[str, Any], r: QRectF, distance: float) -> None:
        z = r.width() / self.CARD.width()
        p.save()
        clip = QPainterPath()
        clip.addRoundedRect(r, 18 * z, 18 * z)
        p.setClipPath(clip)
        p.drawPixmap(r, self._picture(story), QRectF(self._picture(story).rect()))
        shade = QLinearGradient(r.topLeft(), r.bottomLeft())
        shade.setColorAt(0.25, QColor(8, 11, 20, 0))
        shade.setColorAt(0.62, QColor(8, 11, 20, 205))
        shade.setColorAt(1.0, QColor(8, 11, 20, 240))
        p.fillRect(r, shade)

        def text(y: float, h: float, content: str, px: float, color: str, family: str = "", bold: bool = True) -> None:
            f = QFont(family) if family else QFont(self.font())
            f.setPixelSize(max(6, round(px * z)))
            f.setBold(bold)
            p.setFont(f)
            p.setPen(QColor(color))
            box = QRectF(r.left() + 18 * z, r.top() + y * z, r.width() - 36 * z, h * z)
            p.drawText(box, int(Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap), content)

        text(142, 52, story["title_ar"], 27, "#FDE68A", "Amiri")
        if self.lang != "ar":
            text(194, 50, story["title_de"], 17, "#FFFFFF")
        text(248, 38, story["surah_ref"], 12.5, "#CBD5E1", bold=False)
        badge = QRectF(r.left() + 14 * z, r.top() + 14 * z, 44 * z, 30 * z)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#0D9488") if story["id"] in self.done else QColor(8, 11, 20, 190))
        p.drawRoundedRect(badge, 10 * z, 10 * z)
        f = QFont(self.font())
        f.setPixelSize(max(6, round(15 * z)))
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor("#FFFFFF"))
        p.drawText(badge, Qt.AlignmentFlag.AlignCenter, ("✓" if story["id"] in self.done else "") + str(story["number"]))
        if distance > 0.02:  # cards at the side step back
            veil = QColor(self.colors["bg"])
            veil.setAlphaF(min(0.62, distance * 0.24))
            p.fillRect(r, veil)
        p.restore()
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(self.colors["primary"] if distance < 0.5 else self.colors["border_strong"]), 3 if distance < 0.5 else 1))
        p.drawRoundedRect(r, 18 * z, 18 * z)

    def card_at(self, pos: QPointF) -> int:
        return next((i for i in reversed(self._order()) if self._card_rect(i).contains(pos)), -1)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        hit = self.card_at(event.position()) >= 0
        self.setCursor(Qt.CursorShape.PointingHandCursor if hit else Qt.CursorShape.ArrowCursor)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        i = self.card_at(event.position())
        if i == self.index:
            self.opened.emit(i)
        elif i >= 0:
            self.go(i)

    def wheelEvent(self, event) -> None:  # noqa: N802
        d = event.angleDelta()
        self._wheel += d.y() or d.x()
        if abs(self._wheel) >= 120:
            self.go(self.index + (-1 if self._wheel > 0 else 1))
            self._wheel = 0
        event.accept()


class StoryText(ThemedWidget):
    """Arabic text from right to left. Words appear letter by letter; below each one its pronunciation."""

    hovered = Signal(int)  # -1 when the mouse leaves the word
    clicked = Signal(int)

    def __init__(self, parent=None) -> None:
        super().__init__("warm", parent)
        self.words: list[dict[str, Any]] = []
        self.written: list[float] = []  # characters shown per word
        self.active, self.hover = -1, -1
        self.show_latin, self.px = True, 44
        self.room = 0  # height the text may fill
        self._shapes: list[tuple] = []
        self._cells: list[QRectF] = []
        self.setMouseTracking(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

    # ------------------------------------------------------------------ content
    def set_words(self, words: list[dict[str, Any]], *, written: bool = True) -> None:
        self.words, self.active, self.hover = words, -1, -1
        self.written = [float(len(w["ar"])) if written else 0.0 for w in words]
        self._arrange()

    def set_latin(self, on: bool) -> None:
        self.show_latin = on
        self._arrange()

    def write(self, index: int, part: float) -> None:
        """Word index is being written; everything before it is complete, everything after it is still empty."""
        for i, w in enumerate(self.words):
            n = len(w["ar"])
            self.written[i] = float(n) if i < index else 0.0 if i > index else max(0.0, min(1.0, part)) * n
        self.active = index
        self.update()

    def write_all(self) -> None:
        self.written = [float(len(w["ar"])) for w in self.words]
        self.active = -1
        self.update()

    # ------------------------------------------------------------------ layout
    def _latin_font(self) -> QFont:
        f = QFont(self.font())
        f.setPixelSize(14)
        return f

    def set_room(self, height: int) -> None:
        if height != self.room:
            self.room = height
            self._arrange()

    def _arrange(self) -> None:
        """Largest letters with which the whole text is visible."""
        for self.px in (64, 58, 52, 46, 40):
            self._shapes = [text_path(w["ar"], self.px) for w in self.words]
            if self._place_words() <= self.room:
                break
        self.setMinimumHeight(self._height)
        self.update()

    def _place_words(self) -> int:
        fm = QFontMetricsF(self._latin_font())
        x, y = float(self.width() - 6), 4.0
        row = self.px * 1.95 + (24 if self.show_latin else 0)
        self._cells = []
        for w, (_, _, width) in zip(self.words, self._shapes):
            cell = max(width, fm.horizontalAdvance(w.get("latin", "")) if self.show_latin else 0) + 16
            if x - cell < 4 and x < self.width() - 6:
                x, y = float(self.width() - 6), y + row + 6
            self._cells.append(QRectF(x - cell, y, cell, row))
            x -= cell + 4
        self._height = int(y + row + 6)
        return self._height

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self._arrange()

    def word_rect(self, index: int) -> QRect:
        return self._cells[index].toRect()

    # ------------------------------------------------------------------ paint and mouse
    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = self.colors
        for i, (w, cell) in enumerate(zip(self.words, self._cells)):
            shape, ranges, width = self._shapes[i]
            if i in (self.active, self.hover):
                key = "primary" if i == self.active else "indigo"
                p.setPen(QPen(QColor(c[f"{key}_border"]), 1.5))
                p.setBrush(QColor(c[f"{key}_soft"]))
                p.drawRoundedRect(cell, 10, 10)
            p.save()
            p.translate(cell.center().x() - width / 2, cell.top() + self.px * 1.32)
            faint = QColor(c["muted"])
            faint.setAlpha(38)
            p.fillPath(shape, faint)  # shows where the next words will stand
            color = c["primary"] if i == self.active else c["indigo"] if i == self.hover else c["text"]
            if self.written[i] >= len(w["ar"]):
                p.fillPath(shape, QColor(color))
            else:
                paint_written(p, shape, ranges, self.written[i], color)
            p.restore()
            if self.show_latin and (self.written[i] > 0 or i == self.hover):
                f = self._latin_font()
                f.setBold(i == self.active)
                p.setFont(f)
                p.setPen(QColor(c["teal"]))
                p.drawText(QRectF(cell.left() - 6, cell.bottom() - 26, cell.width() + 12, 22),
                           Qt.AlignmentFlag.AlignCenter, w.get("latin", ""))

    def _word_at(self, pos: QPointF) -> int:
        return next((i for i, cell in enumerate(self._cells) if cell.contains(pos)), -1)

    def _set_hover(self, index: int) -> None:
        if index != self.hover:
            self.hover = index
            self.setCursor(Qt.CursorShape.PointingHandCursor if index >= 0 else Qt.CursorShape.ArrowCursor)
            self.update()
            self.hovered.emit(index)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        self._set_hover(self._word_at(event.position()))

    def leaveEvent(self, _event) -> None:  # noqa: N802
        self._set_hover(-1)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if (i := self._word_at(event.position())) >= 0:
            self.clicked.emit(i)
