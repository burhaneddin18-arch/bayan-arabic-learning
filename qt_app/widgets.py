"""Reusable high-craft Qt6 widgets: crisp SVG/Raster MediaImageWidget & QPainter TraceCanvasWidget."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QByteArray, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QMouseEvent,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QWidget

from qt_app.i18n import resolve_media_path


class MediaImageWidget(QWidget):
    """Renders both watercolor raster images and editorial SVGs crisply with rounded corners."""

    clicked = Signal()

    def __init__(self, radius: int = 14, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._radius = radius
        self._pixmap: QPixmap | None = None
        self._svg: QSvgRenderer | None = None
        self._path: Path | None = None
        self.setMinimumSize(100, 75)

    def set_svg_bytes(self, svg_bytes: bytes) -> None:
        self._pixmap = None
        self._svg = QSvgRenderer(QByteArray(svg_bytes))
        self.update()

    def set_media(self, url_or_path: str) -> None:
        self._pixmap = None
        self._svg = None
        p = resolve_media_path(url_or_path)
        self._path = p
        if p and p.exists():
            if p.suffix.lower() == ".svg":
                self._svg = QSvgRenderer(str(p))
            else:
                self._pixmap = QPixmap(str(p))
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        rect = QRectF(0.5, 0.5, self.width() - 1.0, self.height() - 1.0)
        clip = QPainterPath()
        clip.addRoundedRect(rect, self._radius, self._radius)
        painter.setClipPath(clip)
        painter.fillRect(rect, QColor("#F0E9DC"))

        if self._svg and self._svg.isValid():
            self._svg.render(painter, rect)
        elif self._pixmap and not self._pixmap.isNull():
            # Cover-crop smoothly while preserving aspect ratio
            scaled = self._pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)

        painter.setClipping(False)
        painter.setPen(QPen(QColor("#E5DDD0"), 1.2))
        painter.drawRoundedRect(rect, self._radius, self._radius)


class TraceCanvasWidget(QWidget):
    """Interactive Arabic letter handwriting pad with faded calligraphy guide."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._letter = "ا"
        self._strokes: list[list[QPointF]] = []
        self._current: list[QPointF] = []
        self.setMinimumHeight(155)
        self.setMaximumHeight(180)
        self.setCursor(Qt.CursorShape.CrossCursor)

    def set_letter(self, letter: str) -> None:
        self._letter = letter
        self._strokes.clear()
        self._current.clear()
        self.update()

    def clear_canvas(self) -> None:
        self._strokes.clear()
        self._current.clear()
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._current = [event.position()]
            self.update()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._current:
            self._current.append(event.position())
            self.update()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self._current:
            self._strokes.append(self._current)
            self._current = []
            self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        rect = QRectF(1, 1, self.width() - 2, self.height() - 2)
        painter.fillRect(rect, QColor("#FFFDF9"))

        # Dashed border & writing baseline
        border_pen = QPen(QColor("#D3C7B5"), 1.5, Qt.PenStyle.DashLine)
        painter.setPen(border_pen)
        painter.drawRoundedRect(rect, 12, 12)

        baseline_y = self.height() * 0.68
        painter.setPen(QPen(QColor("#E5DDD0"), 1.2, Qt.PenStyle.DashLine))
        painter.drawLine(QPointF(20, baseline_y), QPointF(self.width() - 20, baseline_y))

        # Faded Arabic guide glyph (adapts cleanly for single letters and full words)
        clean_len = len([c for c in self._letter if not ("\u064b" <= c <= "\u065f" or c == "\u0670")])
        font_pt = 74 if clean_len <= 2 else (54 if clean_len <= 5 else 42)
        guide_font = QFont("Amiri", font_pt)
        guide_font.setBold(True)
        painter.setFont(guide_font)
        painter.setPen(QColor(180, 83, 9, 46))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self._letter)

        # User ink strokes
        ink_pen = QPen(QColor("#1C1917"), 5.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(ink_pen)
        for stroke in self._strokes + ([self._current] if self._current else []):
            if len(stroke) < 2:
                continue
            path = QPainterPath(stroke[0])
            for pt in stroke[1:]:
                path.lineTo(pt)
            painter.drawPath(path)
