"""
100 % Offline Combined Scholarly Majlis & Visual Iʿrāb Block Animation Stage
for Bayan Level C (Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik).

Supports 3 toggleable live modes ("alle 3 kombinieren"):
  - "combined" (default): Animated Ibn Mālik & Ibn ʿAqīl flanking a live Moorish-arch
    stage with interactive color-coded Iʿrāb & Grammar Block animations in the center!
  - "majlis": Full scholarly Majlis salon with Ibn Mālik reciting in Rajaz meter &
    Ibn ʿAqīl explaining with lip-sync, illuminated scroll, bookstand (Raḥl) & lantern.
  - "irab": Full-width interactive Grammar & Iʿrāb Block Theater with glowing case
    endings (ـُ / ـَ / ـِ / ـْ), rule-transformation arrows, and live animated demos.
"""

from __future__ import annotations

import math
from typing import Any

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QLinearGradient,
    QMouseEvent,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
)
from PySide6.QtWidgets import QWidget


# Color palette for grammatical Iʿrāb roles (high contrast on warm parchment)
IRAB_COLORS: dict[str, tuple[str, str, str]] = {
    # key: (fill_bg, border_accent, text_dark)
    "subject": ("#DBEAFE", "#1D4ED8", "#1E3A8A"),      # Royal Blue — Subjekt / Mubtadaʾ / Fāʿil
    "predicate": ("#CCFBF1", "#0F766E", "#134E4A"),    # Emerald Teal — Prädikat / Khabar
    "verb": ("#FEE2E2", "#B91C1C", "#7F1D1D"),         # Crimson — Verb / Partizip
    "object": ("#FEF3C7", "#B45309", "#78350F"),       # Golden Amber — Objekt / Naṣb
    "particle": ("#F3E8FF", "#7E22CE", "#581C87"),     # Amethyst — Partikel / Nāsikh
    "modifier": ("#E0E7FF", "#4338CA", "#312E81"),     # Indigo — Genitiv / Attribut / Badal
}


class IbnAqilAnimationWidget(QWidget):
    """Combined Scholarly Majlis (Ibn Mālik & Ibn ʿAqīl) + Visual Iʿrāb Block Stage."""

    clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.lang: str = "de"
        self.mode: str = "combined"  # "combined" | "majlis" | "irab"
        self.anim_mode: str = "word_sort"
        self.accent_hex: str = "#B45309"

        self.title_ar: str = "الكَلَامُ وَمَا يَتَأَلَّفُ مِنْهُ"
        self.title_de: str = "Das Wort, der Satz & die 3 Wortarten"
        self.badge_text: str = "#01 · B2"
        self.demo_label_de: str = ""
        self.demo_label_ar: str = ""

        self._bubble_ar: str = ""
        self._bubble_de: str = ""
        self._speaker: str = "malik"  # "malik" (reciting verse) | "aqil" (explaining sharh)
        self._irab_blocks: list[dict[str, str]] = []
        self._highlighted_block: int = -1

        self._phase: float = 0.0
        self._playing: bool = True
        self._pulse_ticks: int = 0
        self._rule_burst_ticks: int = 0

        self.setMinimumHeight(232)
        self.setMaximumHeight(258)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._timer = QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    # ------------------------------------------------------------------ Public API
    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.update()

    def set_mode(self, mode: str) -> None:
        if mode in ("combined", "majlis", "irab"):
            self.mode = mode
            self.update()

    def set_chapter(
        self,
        *,
        anim_mode: str,
        accent: str,
        title_ar: str,
        title_de: str,
        badge_text: str,
        demo_label_de: str,
        demo_label_ar: str,
        first_verse_ar: str,
        first_verse_de: str,
        irab_blocks: list[dict[str, str]],
    ) -> None:
        self.anim_mode = anim_mode or "word_sort"
        self.accent_hex = accent or "#B45309"
        self.title_ar = title_ar
        self.title_de = title_de
        self.badge_text = badge_text
        self.demo_label_de = demo_label_de
        self.demo_label_ar = demo_label_ar
        self._bubble_ar = first_verse_ar
        self._bubble_de = first_verse_de
        self._speaker = "malik"
        self._irab_blocks = list(irab_blocks or [])
        self._highlighted_block = -1
        self._pulse_ticks = 0
        self._rule_burst_ticks = 55
        self.update()

    def set_speech(
        self,
        text_ar: str,
        text_de: str = "",
        *,
        speaker: str = "malik",
        speaking_ticks: int = 120,
    ) -> None:
        self._bubble_ar = text_ar
        self._bubble_de = text_de
        self._speaker = speaker if speaker in ("malik", "aqil") else "malik"
        self._pulse_ticks = speaking_ticks
        self.update()

    def highlight_block(self, index: int, *, burst_ticks: int = 90) -> None:
        self._highlighted_block = index
        self._rule_burst_ticks = burst_ticks
        self._speaker = "aqil"
        self._pulse_ticks = max(self._pulse_ticks, 60)
        self.update()

    def trigger_rule_demo(self) -> None:
        self._rule_burst_ticks = 140
        self._speaker = "aqil"
        self._pulse_ticks = 95
        self.update()

    def toggle_play(self) -> bool:
        self._playing = not self._playing
        if self._playing:
            self._timer.start()
        else:
            self._timer.stop()
        self.update()
        return self._playing

    def is_playing(self) -> bool:
        return self._playing

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def _tick(self) -> None:
        self._phase += 0.055
        if self._phase > math.tau * 100:
            self._phase = 0.0
        if self._pulse_ticks > 0:
            self._pulse_ticks -= 1
        if self._rule_burst_ticks > 0:
            self._rule_burst_ticks -= 1
        self.update()

    # ------------------------------------------------------------------ Paint
    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = float(self.width())
        h = float(self.height())
        rect = QRectF(1.0, 1.0, w - 2.0, h - 2.0)

        clip = QPainterPath()
        clip.addRoundedRect(rect, 18.0, 18.0)
        p.setClipPath(clip)

        # 1. Warm classical scholarly backdrop (parchment & deep Moorish arch glow)
        bg_grad = QLinearGradient(0, 0, 0, h)
        if self.mode == "irab":
            bg_grad.setColorAt(0.0, QColor("#1E293B"))
            bg_grad.setColorAt(0.55, QColor("#172033"))
            bg_grad.setColorAt(1.0, QColor("#0F172A"))
        else:
            bg_grad.setColorAt(0.0, QColor("#241914"))
            bg_grad.setColorAt(0.45, QColor("#3B281E"))
            bg_grad.setColorAt(1.0, QColor("#2A1C15"))
        p.fillRect(rect, bg_grad)

        # Decorative Moorish arch silhouette & lantern glow
        self._draw_moorish_backdrop(p, w, h)

        # Mode-specific stage content
        if self.mode == "majlis":
            self._draw_majlis_full(p, w, h)
        elif self.mode == "irab":
            self._draw_irab_full(p, w, h)
        else:
            self._draw_combined_stage(p, w, h)

        # Top-left badge & top-right animated indicator
        self._draw_header_pills(p, w)

        # Outer border — ALWAYS NoBrush so it never fills over the canvas!
        p.setClipping(False)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#D4AF37"), 1.6))
        p.drawRoundedRect(rect, 18.0, 18.0)
        p.end()

    # ------------------------------------------------------------------ Backdrop
    def _draw_moorish_backdrop(self, p: QPainter, w: float, h: float) -> None:
        # Subtle warm radial ambient glow near top center
        glow_alpha = int(42 + 12 * math.sin(self._phase * 1.4))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(245, 198, 92, glow_alpha))
        p.drawEllipse(QPointF(w * 0.5, h * 0.24), w * 0.34, h * 0.48)

        # Moorish arch outline framing the stage
        arch_pen = QPen(QColor(212, 175, 55, 65), 1.4)
        p.setPen(arch_pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        margin_x = w * 0.08
        arch_path = QPainterPath()
        arch_path.moveTo(margin_x, h)
        arch_path.lineTo(margin_x, h * 0.42)
        arch_path.quadTo(margin_x, h * 0.06, w * 0.5, h * 0.04)
        arch_path.quadTo(w - margin_x, h * 0.06, w - margin_x, h * 0.42)
        arch_path.lineTo(w - margin_x, h)
        p.drawPath(arch_path)

        # Hanging golden brass lantern (Fānūs) gently swaying at top-center
        if self.mode != "irab":
            sway = math.sin(self._phase * 0.9) * 3.5
            lx = w * 0.5 + sway
            p.setPen(QPen(QColor("#D4AF37"), 1.6))
            p.drawLine(QPointF(w * 0.5, 0), QPointF(lx, 18))
            p.setBrush(QColor(251, 191, 36, 210))
            p.drawRoundedRect(QRectF(lx - 7, 18, 14, 18), 5, 5)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(254, 240, 138, 80))
            p.drawEllipse(QPointF(lx, 27), 16, 14)

        # Warm carpet / wooden floor band
        floor_y = h - 22.0
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(120, 53, 15, 120) if self.mode != "irab" else QColor(30, 41, 59, 170))
        p.drawRect(QRectF(0, floor_y, w, 24))
        p.setPen(QPen(QColor(212, 175, 55, 110), 1.2))
        p.drawLine(QPointF(0, floor_y), QPointF(w, floor_y))

    # ------------------------------------------------------------------ Scholar Portraits
    def _draw_scholar(
        self,
        p: QPainter,
        cx: float,
        base_y: float,
        *,
        is_malik: bool,
        speaking: bool,
        scale: float = 1.0,
    ) -> None:
        p.save()
        p.translate(cx, base_y)
        p.scale(scale, scale)

        bob = math.sin(self._phase * (2.6 if speaking else 1.1) + (0.0 if is_malik else 1.7)) * (2.6 if speaking else 1.1)
        p.translate(0, bob)

        # Embroidered Majlis cushion
        p.setPen(QPen(QColor("#D4AF37"), 1.2))
        p.setBrush(QColor("#7C2D12") if is_malik else QColor("#1E3A8A"))
        p.drawRoundedRect(QRectF(-38, -10, 76, 15), 7, 7)

        # Scholarly robe (Jubbah)
        robe_color = QColor("#0F766E") if is_malik else QColor("#312E81")
        trim_color = QColor("#D4AF37")
        p.setPen(QPen(trim_color, 1.5))
        p.setBrush(robe_color)
        robe = QPainterPath()
        robe.moveTo(-30, -8)
        robe.quadTo(-26, -54, -12, -62)
        robe.lineTo(12, -62)
        robe.quadTo(26, -54, 30, -8)
        robe.closeSubpath()
        p.drawPath(robe)

        # Gold scarf / inner vest
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#FDE68A"))
        p.drawRoundedRect(QRectF(-6, -60, 12, 46), 4, 4)

        # Head
        p.setBrush(QColor("#F2C9A0"))
        p.setPen(QPen(QColor("#B4845C"), 1.0))
        p.drawEllipse(QPointF(0, -76), 16, 17)

        # Scholar's turban (ʿImāma)
        p.setBrush(QColor("#FFFDF7"))
        p.setPen(QPen(QColor("#D6C7B2"), 1.2))
        p.drawEllipse(QPointF(0, -90), 21, 11)
        p.drawEllipse(QPointF(0, -95), 16, 8)
        # Turban gold band
        p.setPen(QPen(trim_color, 2.0))
        p.drawArc(QRectF(-19, -97, 38, 14), 10 * 16, 160 * 16)

        # Eyes (blink periodically)
        blink = (math.sin(self._phase * 0.7 + (0.0 if is_malik else 2.2)) > 0.96)
        p.setPen(QPen(QColor("#1C1917"), 1.6))
        if blink:
            p.drawLine(QPointF(-7, -78), QPointF(-3, -78))
            p.drawLine(QPointF(3, -78), QPointF(7, -78))
        else:
            p.setBrush(QColor("#1C1917"))
            p.drawEllipse(QPointF(-5.5, -78), 2.0, 2.2)
            p.drawEllipse(QPointF(5.5, -78), 2.0, 2.2)

        # Noble white/silver scholar beard
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#E7E5E4") if is_malik else QColor("#D6D3D1"))
        beard = QPainterPath()
        beard.moveTo(-13, -70)
        beard.quadTo(-11, -54, 0, -52)
        beard.quadTo(11, -54, 13, -70)
        beard.quadTo(0, -64, -13, -70)
        p.drawPath(beard)

        # Animated mouth (lip-sync when speaking!)
        mouth_open = (2.8 + 2.4 * abs(math.sin(self._phase * 5.2))) if speaking else 1.2
        p.setBrush(QColor("#991B1B") if speaking else QColor("#78350F"))
        p.drawEllipse(QPointF(0, -67), 3.6, mouth_open * 0.75)

        # Prop & gesturing hand
        gest = math.sin(self._phase * (3.6 if speaking else 1.0)) * (6.0 if speaking else 1.5)
        if is_malik:
            # Illuminated Alfiyya poetry scroll held by Ibn Mālik
            p.setBrush(QColor("#FEF3C7"))
            p.setPen(QPen(QColor("#B45309"), 1.3))
            p.drawRoundedRect(QRectF(14, -44 + gest * 0.5, 22, 24), 4, 4)
            p.setPen(QPen(QColor("#92400E"), 1.0))
            p.drawLine(QPointF(18, -37 + gest * 0.5), QPointF(32, -37 + gest * 0.5))
            p.drawLine(QPointF(18, -31 + gest * 0.5), QPointF(30, -31 + gest * 0.5))
            p.drawLine(QPointF(18, -25 + gest * 0.5), QPointF(32, -25 + gest * 0.5))
        else:
            # Pointing / explaining gesture + quill pen by Ibn ʿAqīl
            p.setPen(QPen(QColor("#FDE68A"), 2.0))
            p.drawLine(QPointF(-24, -36 - gest * 0.6), QPointF(-38, -50 - gest * 0.8))
            p.setBrush(QColor("#F2C9A0"))
            p.setPen(QPen(QColor("#B4845C"), 1.0))
            p.drawEllipse(QPointF(-24, -36 - gest * 0.6), 4.8, 4.8)

        # Nameplate underneath scholar
        name_txt = "ابْنُ مَالِكٍ" if is_malik else "ابْنُ عَقِيلٍ"
        sub_txt = "Ibn Mālik" if is_malik else "Ibn ʿAqīl"
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(28, 25, 23, 210))
        p.drawRoundedRect(QRectF(-38, 6, 76, 18), 6, 6)
        p.setPen(QColor("#FDE68A") if speaking else QColor("#E7E5E4"))
        nf = QFont("Amiri" if self.lang == "ar" else "DejaVu Sans", 8, QFont.Weight.Bold)
        p.setFont(nf)
        p.drawText(QRectF(-38, 6, 76, 18), Qt.AlignmentFlag.AlignCenter, name_txt if self.lang == "ar" else sub_txt)

        p.restore()

    # ------------------------------------------------------------------ Mode 1: Combined Stage
    def _draw_combined_stage(self, p: QPainter, w: float, h: float) -> None:
        is_speaking = self._pulse_ticks > 0
        malik_speaking = is_speaking and self._speaker == "malik"
        aqil_speaking = is_speaking and self._speaker == "aqil"

        # Scholars flanking left & right
        self._draw_scholar(p, 74.0, h - 26.0, is_malik=True, speaking=malik_speaking, scale=0.88)
        self._draw_scholar(p, w - 74.0, h - 26.0, is_malik=False, speaking=aqil_speaking, scale=0.88)

        # Center area between scholars
        cx1 = 138.0
        cw = max(260.0, w - 276.0)

        # Upper Parchment Speech Banner (current Alfiyya verse or Sharḥ line)
        bubble_rect = QRectF(cx1, 38.0, cw, 68.0)
        p.setBrush(QColor(255, 253, 247, 242))
        p.setPen(QPen(QColor("#D4AF37"), 1.6))
        p.drawRoundedRect(bubble_rect, 12.0, 12.0)

        # Arabic line
        p.setPen(QColor("#1C1917"))
        f_ar = QFont("Amiri", 15, QFont.Weight.Bold)
        p.setFont(f_ar)
        p.drawText(
            QRectF(bubble_rect.left() + 12, bubble_rect.top() + 5, bubble_rect.width() - 24, 34),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
            self._bubble_ar or self.title_ar,
        )

        # Subtitle / German meaning or Arabic demo label
        p.setPen(QColor("#57534E"))
        f_sub = QFont("Amiri" if self.lang == "ar" else "DejaVu Sans", 10 if self.lang == "ar" else 9)
        p.setFont(f_sub)
        sub = (self.demo_label_ar or self.title_ar) if self.lang == "ar" else (self._bubble_de or self.demo_label_de)
        p.drawText(
            QRectF(bubble_rect.left() + 12, bubble_rect.top() + 39, bubble_rect.width() - 24, 24),
            Qt.AlignmentFlag.AlignCenter,
            sub[:96] + ("…" if len(sub) > 96 else ""),
        )

        # Lower Interactive Color-Coded Iʿrāb Blocks Strip
        blocks_rect = QRectF(cx1, 114.0, cw, h - 142.0)
        self._draw_irab_blocks_area(p, blocks_rect, compact=True)

    # ------------------------------------------------------------------ Mode 2: Full Majlis
    def _draw_majlis_full(self, p: QPainter, w: float, h: float) -> None:
        is_speaking = self._pulse_ticks > 0
        malik_speaking = is_speaking and self._speaker == "malik"
        aqil_speaking = is_speaking and self._speaker == "aqil"

        # Scholars slightly larger, facing a central wooden bookstand (Raḥl)
        self._draw_scholar(p, w * 0.16, h - 26.0, is_malik=True, speaking=malik_speaking, scale=1.02)
        self._draw_scholar(p, w * 0.84, h - 26.0, is_malik=False, speaking=aqil_speaking, scale=1.02)

        # Center wooden bookstand (Raḥl) with open Alfiyya manuscript
        rx = w * 0.5
        ry = h - 30.0
        p.setPen(QPen(QColor("#D4AF37"), 1.8))
        p.setBrush(QColor("#78350F"))
        p.drawLine(QPointF(rx - 22, ry + 6), QPointF(rx + 18, ry - 20))
        p.drawLine(QPointF(rx + 22, ry + 6), QPointF(rx - 18, ry - 20))
        # Open book pages
        p.setBrush(QColor("#FEF9EC"))
        p.setPen(QPen(QColor("#B45309"), 1.3))
        left_pg = QPolygonF([QPointF(rx, ry - 14), QPointF(rx - 30, ry - 22), QPointF(rx - 26, ry - 6), QPointF(rx, ry - 2)])
        right_pg = QPolygonF([QPointF(rx, ry - 14), QPointF(rx + 30, ry - 22), QPointF(rx + 26, ry - 6), QPointF(rx, ry - 2)])
        p.drawPolygon(left_pg)
        p.drawPolygon(right_pg)

        # Large illuminated parchment card in center
        card = QRectF(w * 0.27, 42.0, w * 0.46, h - 104.0)
        p.setBrush(QColor(255, 253, 247, 246))
        p.setPen(QPen(QColor("#D4AF37"), 2.0))
        p.drawRoundedRect(card, 14.0, 14.0)

        # Speaker tag inside card
        spk_txt = (
            ("الإِمَامُ ابْنُ مَالِكٍ يَنْظِمُ" if self.lang == "ar" else "Ibn Mālik rezitiert (بَحْرُ الرَّجَزِ)")
            if self._speaker == "malik"
            else ("الإِمَامُ ابْنُ عَقِيلٍ يَشْرَحُ" if self.lang == "ar" else "Ibn ʿAqīl erläutert (الشَّرْحُ)")
        )
        p.setPen(QColor("#B45309"))
        p.setFont(QFont("DejaVu Sans", 8, QFont.Weight.Bold))
        p.drawText(QRectF(card.left() + 12, card.top() + 8, card.width() - 24, 18), Qt.AlignmentFlag.AlignCenter, spk_txt)

        # Vocalized Arabic verse/quote
        p.setPen(QColor("#1C1917"))
        p.setFont(QFont("Amiri", 17, QFont.Weight.Bold))
        p.drawText(
            QRectF(card.left() + 14, card.top() + 28, card.width() - 28, 54),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
            self._bubble_ar or self.title_ar,
        )

        # Translation
        p.setPen(QColor("#44403C"))
        p.setFont(QFont("DejaVu Sans", 9))
        p.drawText(
            QRectF(card.left() + 14, card.top() + 82, card.width() - 28, card.height() - 90),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
            self._bubble_de or self.title_de,
        )

    # ------------------------------------------------------------------ Mode 3: Full Iʿrāb Theater
    def _draw_irab_full(self, p: QPainter, w: float, h: float) -> None:
        # Rule title banner at top
        banner_txt = self.demo_label_ar if self.lang == "ar" else (self.demo_label_de or self.title_de)
        p.setPen(QColor("#FDE68A"))
        p.setFont(QFont("Amiri" if self.lang == "ar" else "DejaVu Sans", 11, QFont.Weight.Bold))
        p.drawText(QRectF(24, 38, w - 48, 26), Qt.AlignmentFlag.AlignCenter, banner_txt)

        # Full-width animated Iʿrāb blocks
        blocks_rect = QRectF(26.0, 72.0, w - 52.0, h - 104.0)
        self._draw_irab_blocks_area(p, blocks_rect, compact=False)

    # ------------------------------------------------------------------ Shared Iʿrāb Block Renderer
    def _draw_irab_blocks_area(self, p: QPainter, area: QRectF, *, compact: bool) -> None:
        blocks = self._irab_blocks
        if not blocks:
            return

        # Display Arabic sentence in natural RTL order (block 0 on the right, last block on the left!)
        n = len(blocks)
        gap = 10.0 if compact else 14.0
        tile_w = min(190.0 if not compact else 155.0, (area.width() - gap * (n - 1)) / max(1, n))
        total_w = tile_w * n + gap * (n - 1)
        start_x = area.center().x() - total_w * 0.5
        tile_h = min(92.0 if compact else 124.0, area.height() - 10.0)
        base_y = area.center().y() - tile_h * 0.5

        burst = self._rule_burst_ticks > 0
        # Draw subtle animated grammar connector arrows between tiles (right -> left)
        if n > 1:
            arrow_y = base_y + tile_h * 0.44
            pen_col = QColor("#FBBF24") if burst else QColor(212, 175, 55, 130)
            p.setPen(QPen(pen_col, 2.0 if burst else 1.4, Qt.PenStyle.DashLine))
            for idx in range(n - 1):
                # Visual position of idx (from right) and idx+1 (to its left)
                x_right_tile_left = start_x + (n - 1 - idx) * (tile_w + gap)
                x_left_tile_right = x_right_tile_left - gap
                p.drawLine(QPointF(x_right_tile_left, arrow_y), QPointF(x_left_tile_right, arrow_y))

        # Draw each Iʿrāb tile RTL (idx 0 at rightmost slot!)
        for idx, b in enumerate(blocks):
            vis_slot = n - 1 - idx
            tx = start_x + vis_slot * (tile_w + gap)

            # Gentle floating wave; stronger lift on highlighted tile or during rule burst!
            is_hi = (idx == self._highlighted_block)
            lift = 0.0
            if is_hi:
                lift = -7.0 - 2.5 * math.sin(self._phase * 4.0)
            elif burst:
                lift = -4.5 * math.sin(self._phase * 3.5 - idx * 0.9)
            else:
                lift = -1.6 * math.sin(self._phase * 1.6 + idx * 0.8)

            ty = base_y + lift
            tile_rect = QRectF(tx, ty, tile_w, tile_h)

            bg_hex, border_hex, text_hex = IRAB_COLORS.get(
                b.get("color_key", "modifier"), IRAB_COLORS["modifier"]
            )

            # Glow halo if highlighted or bursting
            if is_hi or (burst and idx == int(self._phase * 1.4) % n):
                p.setPen(Qt.PenStyle.NoPen)
                halo = QColor(border_hex)
                halo.setAlpha(90)
                p.setBrush(halo)
                p.drawRoundedRect(tile_rect.adjusted(-4, -4, 4, 4), 14.0, 14.0)

            # Tile card
            p.setBrush(QColor(bg_hex))
            p.setPen(QPen(QColor(border_hex), 2.4 if is_hi else 1.6))
            p.drawRoundedRect(tile_rect, 12.0, 12.0)

            # Arabic word
            p.setPen(QColor(text_hex))
            p.setFont(QFont("Amiri", 15 if compact else 18, QFont.Weight.Bold))
            p.drawText(
                QRectF(tx + 4, ty + 4, tile_w - 8, 34 if compact else 42),
                Qt.AlignmentFlag.AlignCenter,
                b.get("word_ar", ""),
            )

            # Grammatical role label (DE or AR)
            role_txt = b.get("role_ar", "") if self.lang == "ar" else b.get("role_de", "")
            p.setPen(QColor("#334155"))
            p.setFont(QFont("Amiri" if self.lang == "ar" else "DejaVu Sans", 8 if compact else 9, QFont.Weight.Bold))
            p.drawText(
                QRectF(tx + 4, ty + (36 if compact else 48), tile_w - 8, 22 if compact else 28),
                Qt.AlignmentFlag.AlignCenter,
                role_txt,
            )

            # Glowing case badge pill at bottom of tile (ـُ Rafʿ / ـَ Naṣb / ـِ Dscharr / ـْ Dschazm)
            pill_h = 20.0 if compact else 24.0
            pill_rect = QRectF(tx + 8, ty + tile_h - pill_h - 6, tile_w - 16, pill_h)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(border_hex))
            p.drawRoundedRect(pill_rect, 8.0, 8.0)

            p.setPen(QColor("#FFFFFF"))
            p.setFont(QFont("DejaVu Sans", 8 if compact else 9, QFont.Weight.Bold))
            p.drawText(pill_rect, Qt.AlignmentFlag.AlignCenter, b.get("case_mark", ""))

    # ------------------------------------------------------------------ Top Pills & Equalizer
    def _draw_header_pills(self, p: QPainter, w: float) -> None:
        # Left badge: chapter number & CEFR level
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(self.accent_hex))
        p.drawRoundedRect(QRectF(12, 10, 96, 22), 10, 10)
        p.setPen(QColor("#FFFFFF"))
        p.setFont(QFont("DejaVu Sans", 8, QFont.Weight.Bold))
        p.drawText(QRectF(12, 10, 96, 22), Qt.AlignmentFlag.AlignCenter, self.badge_text)

        # Right status pill: animated equalizer when speaking, else click hint
        if self._pulse_ticks > 0:
            eq_rect = QRectF(w - 110, 10, 98, 22)
            p.setBrush(QColor(15, 118, 110, 225))
            p.drawRoundedRect(eq_rect, 10, 10)
            p.setBrush(QColor("#FDE68A"))
            for i in range(5):
                bar_h = 5.0 + 10.0 * abs(math.sin(self._phase * 4.5 + i * 0.9))
                p.drawRoundedRect(QRectF(w - 96 + i * 7, 21 - bar_h * 0.5, 4, bar_h), 2, 2)
            p.setPen(QColor("#FFFFFF"))
            p.setFont(QFont("DejaVu Sans", 8, QFont.Weight.Bold))
            p.drawText(QRectF(w - 58, 10, 44, 22), Qt.AlignmentFlag.AlignCenter, "صَوْت" if self.lang == "ar" else "Audio")
        else:
            hint_rect = QRectF(w - 154, 10, 142, 22)
            p.setBrush(QColor(28, 25, 23, 185))
            p.drawRoundedRect(hint_rect, 10, 10)
            p.setPen(QColor("#FDE68A"))
            p.setFont(QFont("DejaVu Sans", 8))
            hint = "انقر للاستماع 🔊" if self.lang == "ar" else "Klicken = Vers hören 🔊"
            p.drawText(hint_rect, Qt.AlignmentFlag.AlignCenter, hint)
