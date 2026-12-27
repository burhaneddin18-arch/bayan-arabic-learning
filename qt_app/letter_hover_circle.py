"""
Radial Circular Hover Preview ('Kreis-Vorschau') for Bayan v10.0.0 — Stufe 1.

When hovering the mouse over ANY Arabic letter in the Big Letter Tableau,
displays a crisp Figma-styled floating circular diagram showing:
  - Center medallion: The BIG Arabic letter + name
  - 3 satellite medallions arranged in a 120° circle ('im Kreis'):
      1. Anfang (Initial)  : Initial letter form (e.g. بـ) + matching example word
      2. Mitte  (Medial)   : Medial letter form  (e.g. ـبـ) + matching example word
      3. Ende   (Final)    : Final letter form   (e.g. ـب) + matching example word
"""

from __future__ import annotations

import math
from typing import Any

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget


class LetterHoverCircleOverlay(QWidget):
    """Floating circular radial preview showing Anfang / Mitte / Ende letter forms + example words in a circle."""

    SIZE = 440

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(
            parent,
            Qt.WindowType.ToolTip
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setFixedSize(self.SIZE, self.SIZE)

        self._letter_data: dict[str, Any] | None = None
        self._lang: str = "de"
        self._dark: bool = False

    def set_dark_mode(self, dark: bool) -> None:
        self._dark = dark
        if self.isVisible():
            self.update()

    def set_language(self, lang: str) -> None:
        self._lang = lang
        if self.isVisible():
            self.update()

    def set_letter(self, letter_data: dict[str, Any], lang: str = "de", dark: bool = False) -> None:
        self._letter_data = letter_data
        self._lang = lang
        self._dark = dark
        self.update()

    def show_for_tile(self, tile: QWidget, letter_data: dict[str, Any], *, lang: str = "de", dark: bool = False) -> None:
        """Position the circular overlay cleanly beside the hovered letter tile without clipping."""
        self.set_letter(letter_data, lang=lang, dark=dark)
        win = tile.window()
        tile_tl = tile.mapToGlobal(QPoint(0, 0))
        tile_w, tile_h = tile.width(), tile.height()

        if win is not None:
            w_tl = win.mapToGlobal(QPoint(0, 0))
            bound_left = w_tl.x() + 10
            bound_top = w_tl.y() + 10
            bound_right = w_tl.x() + win.width() - 10
            bound_bottom = w_tl.y() + win.height() - 10
        else:
            bound_left, bound_top, bound_right, bound_bottom = 10, 10, 1380, 860

        gap = 14
        # Prefer right of tile, else left of tile
        x = tile_tl.x() + tile_w + gap
        if x + self.SIZE > bound_right:
            x = tile_tl.x() - self.SIZE - gap
        if x < bound_left:
            x = max(bound_left, min(tile_tl.x() + (tile_w - self.SIZE) // 2, bound_right - self.SIZE))

        # Vertically centered on the tile, clamped inside window bounds
        y = tile_tl.y() + (tile_h - self.SIZE) // 2
        y = max(bound_top, min(y, bound_bottom - self.SIZE))

        self.move(int(x), int(y))
        self.show()
        self.raise_()

    # ------------------------------------------------------------------ Helpers
    def _pick_word(self, pos: str) -> dict[str, Any] | None:
        if not self._letter_data:
            return None
        words = self._letter_data.get("words") or []
        for w in words:
            if w.get("position") == pos:
                return w
        return words[0] if words else None

    # ------------------------------------------------------------------ Painting
    def paintEvent(self, _event) -> None:  # noqa: N802
        if not self._letter_data:
            return

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        cx = self.SIZE / 2.0
        cy = self.SIZE / 2.0
        outer_r = self.SIZE / 2.0 - 12.0

        # Theme palette
        if self._dark:
            plate_c1 = QColor("#161B22")
            plate_c2 = QColor("#0D1117")
            plate_border = QColor(99, 102, 241, 140)
            orbit_color = QColor(148, 163, 184, 70)
            node_bg = QColor("#1E293B")
            text_main = QColor("#F1F5F9")
            text_muted = QColor("#94A3B8")
            center_c1 = QColor("#C2410C")
            center_c2 = QColor("#4F46E5")
        else:
            plate_c1 = QColor(255, 255, 255, 248)
            plate_c2 = QColor(248, 247, 244, 248)
            plate_border = QColor(79, 70, 229, 95)
            orbit_color = QColor(148, 163, 184, 110)
            node_bg = QColor("#FFFFFF")
            text_main = QColor("#0F172A")
            text_muted = QColor("#64748B")
            center_c1 = QColor("#C2410C")
            center_c2 = QColor("#D97706")

        # 1. Soft outer shadow halo
        halo = QRadialGradient(cx, cy, outer_r + 10)
        halo.setColorAt(0.82, QColor(15, 23, 42, 42 if not self._dark else 95))
        halo.setColorAt(1.0, QColor(15, 23, 42, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(halo))
        p.drawEllipse(QPointF(cx, cy), outer_r + 10, outer_r + 10)

        # 2. Main circular translucent Figma plate
        plate_grad = QRadialGradient(cx, cy - 30, outer_r * 1.15)
        plate_grad.setColorAt(0.0, plate_c1)
        plate_grad.setColorAt(1.0, plate_c2)
        p.setBrush(QBrush(plate_grad))
        p.setPen(QPen(plate_border, 2.0))
        p.drawEllipse(QPointF(cx, cy), outer_r, outer_r)

        # 3. Connecting circular orbit ring passing through the 3 positional medallions
        orbit_r = 126.0
        orbit_pen = QPen(orbit_color, 2.0, Qt.PenStyle.DashLine)
        p.setPen(orbit_pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(cx, cy), orbit_r, orbit_r)

        forms = self._letter_data.get("forms") or {}
        is_ar = self._lang == "ar"

        # 3 Satellite Nodes arranged cleanly in a 120° circle:
        #   -90° (Top)         : Anfang (Initial)
        #   +30° (Bottom-Right): Mitte  (Medial)
        #  +150° (Bottom-Left) : Ende   (Final)
        specs = [
            (
                -90.0,
                "initial",
                "فِي البِدَايَة" if is_ar else "ANFANG",
                forms.get("initial", self._letter_data.get("letter", "")),
                QColor("#0D9488"),  # Teal
                QColor("#CCFBF1") if not self._dark else QColor(13, 148, 136, 48),
            ),
            (
                30.0,
                "medial",
                "فِي الوَسَط" if is_ar else "MITTE",
                forms.get("medial", self._letter_data.get("letter", "")),
                QColor("#D97706"),  # Amber
                QColor("#FEF3C7") if not self._dark else QColor(217, 119, 6, 48),
            ),
            (
                150.0,
                "final",
                "فِي النِّهَايَة" if is_ar else "ENDE",
                forms.get("final", self._letter_data.get("letter", "")),
                QColor("#4F46E5"),  # Indigo
                QColor("#E0E7FF") if not self._dark else QColor(79, 70, 229, 55),
            ),
        ]

        node_r = 68.0
        for deg, pos_key, label_txt, form_glyph, accent, pill_bg in specs:
            rad = math.radians(deg)
            nx = cx + orbit_r * math.cos(rad)
            ny = cy + orbit_r * math.sin(rad)

            # Spoke line from center to satellite
            spoke_pen = QPen(QColor(accent.red(), accent.green(), accent.blue(), 135), 2.5)
            p.setPen(spoke_pen)
            p.drawLine(QPointF(cx, cy), QPointF(nx, ny))

            # Satellite circular medallion
            p.setPen(QPen(accent, 2.2))
            p.setBrush(QBrush(node_bg))
            p.drawEllipse(QPointF(nx, ny), node_r, node_r)

            # Top badge pill inside satellite
            pill_rect = QRectF(nx - 42, ny - node_r + 12, 84, 18)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(pill_bg))
            p.drawRoundedRect(pill_rect, 9, 9)

            p.setPen(accent if not self._dark else QColor("#F8FAFC"))
            f_pill = QFont("DejaVu Sans", 8, QFont.Weight.Bold)
            p.setFont(f_pill)
            p.drawText(pill_rect, Qt.AlignmentFlag.AlignCenter, label_txt)

            # Positional letter form glyph (e.g. بـ / ـبـ / ـب)
            p.setPen(accent if not self._dark else QColor("#FDE68A"))
            f_form = QFont("Amiri", 22, QFont.Weight.Bold)
            p.setFont(f_form)
            form_rect = QRectF(nx - 56, ny - 40, 112, 38)
            p.drawText(form_rect, Qt.AlignmentFlag.AlignCenter, str(form_glyph))

            # Example word (Arabic + German meaning)
            word = self._pick_word(pos_key)
            if word:
                p.setPen(text_main)
                f_word = QFont("Amiri", 15, QFont.Weight.Bold)
                p.setFont(f_word)
                w_rect = QRectF(nx - 58, ny + 4, 116, 30)
                p.drawText(w_rect, Qt.AlignmentFlag.AlignCenter, str(word.get("ar", "")))

                de_txt = str(word.get("de", "")).split("/")[0].strip()
                if len(de_txt) > 14:
                    de_txt = de_txt[:13] + "…"
                p.setPen(text_muted)
                f_de = QFont("DejaVu Sans", 8, QFont.Weight.DemiBold)
                p.setFont(f_de)
                de_rect = QRectF(nx - 54, ny + 34, 108, 18)
                p.drawText(de_rect, Qt.AlignmentFlag.AlignCenter, de_txt)

        # 4. Center Hero Medallion (drawn last so it sits crisply above spokes)
        center_r = 56.0
        c_grad = QLinearGradient(cx - center_r, cy - center_r, cx + center_r, cy + center_r)
        c_grad.setColorAt(0.0, center_c1)
        c_grad.setColorAt(1.0, center_c2)
        p.setPen(QPen(QColor("#FFFFFF") if not self._dark else QColor("#38BDF8"), 3.0))
        p.setBrush(QBrush(c_grad))
        p.drawEllipse(QPointF(cx, cy), center_r, center_r)

        # Big Arabic letter in center
        p.setPen(QColor("#FFFFFF"))
        f_big = QFont("Amiri", 36, QFont.Weight.Bold)
        p.setFont(f_big)
        p.drawText(QRectF(cx - 48, cy - 42, 96, 56), Qt.AlignmentFlag.AlignCenter, str(self._letter_data.get("letter", "")))

        # Letter name below glyph
        name_txt = str(self._letter_data.get("name_ar" if is_ar else "name_de", ""))
        f_name = QFont("DejaVu Sans", 9, QFont.Weight.Bold)
        p.setFont(f_name)
        p.setPen(QColor(255, 255, 255, 235))
        p.drawText(QRectF(cx - 46, cy + 16, 92, 18), Qt.AlignmentFlag.AlignCenter, name_txt)

        # Subtle bottom click hint inside main circle
        hint = "اِنْقُرْ لِلصُّوَرِ الكَبِيرَةِ" if is_ar else "Klick → Großbild-Karussell"
        f_hint = QFont("DejaVu Sans", 8, QFont.Weight.DemiBold)
        p.setFont(f_hint)
        p.setPen(text_muted)
        p.drawText(QRectF(cx - 100, cy + outer_r - 22, 200, 16), Qt.AlignmentFlag.AlignCenter, hint)

        p.end()
