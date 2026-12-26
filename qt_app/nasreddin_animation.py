"""
100 % Offline Animated Mullah Nasreddin (مُلَّا نَصْرُ الدِّينِ / جُحَا) Stage Widget for Bayan Level B.
Features:
- Iconic animated Mullah Nasreddin with tall white turban, blinking eyes, flowing white beard,
  colorful kaftan, gesturing hand, and live lip-sync when narrating an anecdote!
- His loyal grey donkey (حِمَارُ جُحَا) with wiggling ears, blinking eyes, and swishing tail!
- 10 custom animated anecdote props (lantern, moon_well, pot, coat_feast, tree_branch,
  coins_soup, stars_sky, court_judge, walnut_tree, donkey).
- Crisp comic speech bubble with Arabic narration, grammar tag badge, German translation, and audio equalizer.
"""

from __future__ import annotations

import math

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


NASREDDIN_SCENES: dict[str, tuple[str, str, bool]] = {
    "lantern": ("#1E293B", "#0F172A", True),
    "moon_well": ("#172554", "#0F172A", True),
    "stars_sky": ("#1E1B4B", "#0F172A", True),
    "donkey": ("#FCEBD2", "#F4D3A5", False),
    "pot": ("#F7E7D5", "#E9CCA8", False),
    "coat_feast": ("#F8E5D4", "#ECC7A6", False),
    "tree_branch": ("#E3F2EC", "#C2E3D7", False),
    "coins_soup": ("#FBE9D0", "#F0CFA4", False),
    "court_judge": ("#EAE8F8", "#D4D0F0", False),
    "walnut_tree": ("#E2F1E8", "#C2E2CE", False),
}


class NasreddinAnimationWidget(QWidget):
    """Animated Mullah Nasreddin & Donkey comic theater for Level B grammar anecdotes."""

    clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.scene_id: str = "lantern"
        self.title_ar: str = "مِفْتَاحُ جُحَا تَحْتَ المِصْبَاحِ"
        self.title_de: str = "Der Schlüssel unter der Straßenlaterne"
        self.badge_text: str = "#01 · A2+"
        self.lang: str = "de"

        self._bubble_ar: str = ""
        self._bubble_de: str = ""
        self._grammar_tag: str = ""
        self._is_moral: bool = False

        self._phase: float = 0.0
        self._playing: bool = True
        self._pulse_ticks: int = 0

        self.setMinimumHeight(216)
        self.setMaximumHeight(242)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._timer = QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.update()

    def set_anecdote(
        self,
        *,
        scene_id: str,
        title_ar: str,
        title_de: str,
        badge_text: str,
        first_ar: str = "",
        first_de: str = "",
        grammar_tag: str = "",
    ) -> None:
        self.scene_id = scene_id if scene_id in NASREDDIN_SCENES else "donkey"
        self.title_ar = title_ar
        self.title_de = title_de
        self.badge_text = badge_text
        self._bubble_ar = first_ar or title_ar
        self._bubble_de = first_de or title_de
        self._grammar_tag = grammar_tag
        self._is_moral = False
        self._pulse_ticks = 0
        self.update()

    def set_line(
        self,
        text_ar: str,
        text_de: str = "",
        grammar_tag: str = "",
        *,
        is_moral: bool = False,
        speaking_ticks: int = 120,
    ) -> None:
        self._bubble_ar = text_ar
        self._bubble_de = text_de
        self._grammar_tag = grammar_tag
        self._is_moral = is_moral
        self._pulse_ticks = speaking_ticks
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
        self._phase += 0.06
        if self._phase > math.tau * 100:
            self._phase = 0.0
        if self._pulse_ticks > 0:
            self._pulse_ticks -= 1
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        w = float(self.width())
        h = float(self.height())
        rect = QRectF(1.0, 1.0, w - 2.0, h - 2.0)

        clip = QPainterPath()
        clip.addRoundedRect(rect, 18.0, 18.0)
        p.setClipPath(clip)

        top_c, bot_c, is_dark = NASREDDIN_SCENES.get(self.scene_id, NASREDDIN_SCENES["donkey"])
        grad = QLinearGradient(0, 0, w, h)
        grad.setColorAt(0.0, QColor(top_c))
        grad.setColorAt(1.0, QColor(bot_c))
        p.fillRect(rect, QBrush(grad))

        # 1. Scene-specific animated prop/backdrop
        self._draw_prop_backdrop(p, w, h, is_dark)

        # Warm sandy ground strip
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(15, 23, 42, 115) if is_dark else QColor(146, 98, 52, 42))
        p.drawRect(QRectF(0, h - 28, w, 28))

        # 2. Top badges
        self._draw_badges(p, w, is_dark)

        # 3. Left: Iconic Mullah Nasreddin (with turban, beard & lip-sync!)
        self._draw_nasreddin(p, cx=82.0, base_y=h - 14.0, is_speaking=(self._pulse_ticks > 0), is_dark=is_dark)

        # 4. Right: Loyal Grey Donkey (حِمَارُ جُحَا) with wiggling ears & tail!
        self._draw_donkey(p, cx=w - 84.0, base_y=h - 14.0, is_dark=is_dark)

        # 5. Center Speech Bubble pointing to Nasreddin
        self._draw_speech_bubble(p, w, h, is_dark)

        p.setClipping(False)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#F59E0B") if self._is_moral else (QColor("#334155") if is_dark else QColor("#D6C7B6")), 2.0))
        p.drawRoundedRect(rect, 18.0, 18.0)

    def _draw_badges(self, p: QPainter, w: float, is_dark: bool) -> None:
        bf = QFont("Noto Sans", 9)
        bf.setBold(True)
        p.setFont(bf)

        if self.badge_text:
            bw = max(78.0, p.fontMetrics().horizontalAdvance(self.badge_text) + 18.0)
            brect = QRectF(14, 10, bw, 22)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(245, 158, 11, 55) if is_dark else QColor(255, 253, 249, 220))
            p.drawRoundedRect(brect, 11, 11)
            p.setPen(QColor("#FDE68A") if is_dark else QColor("#B45309"))
            p.drawText(brect, Qt.AlignmentFlag.AlignCenter, self.badge_text)

        tag = (
            ("★ العِبْرَةُ وَالحِكْمَة" if self.lang == "ar" else "★ Nasreddins Pointe")
            if self._is_moral
            else (self._grammar_tag or ("نَادِرَةُ جُحَا" if self.lang == "ar" else "Mullah Nasreddin · Stufe B"))
        )
        tw = max(110.0, p.fontMetrics().horizontalAdvance(tag) + 22.0)
        trect = QRectF(w - tw - 14, 10, tw, 22)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#D97706") if self._is_moral else QColor("#0F766E"))
        p.drawRoundedRect(trect, 11, 11)
        p.setPen(QColor("#FFFFFF"))
        p.drawText(trect, Qt.AlignmentFlag.AlignCenter, tag)

    def _draw_speech_bubble(self, p: QPainter, w: float, h: float, is_dark: bool) -> None:
        bx = 156.0
        bw = max(240.0, w - 318.0)
        by = 38.0
        bh = h - 66.0
        brect = QRectF(bx, by, bw, bh)

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 50 if is_dark else 24))
        p.drawRoundedRect(brect.translated(2, 4), 18, 18)

        bg = (
            (QColor("#292524") if is_dark else QColor("#FFFBEB"))
            if self._is_moral
            else (QColor("#1E293B") if is_dark else QColor("#FFFDF9"))
        )
        border = QColor("#D97706") if self._is_moral else (QColor("#0F766E") if self._pulse_ticks > 0 else QColor("#94A3B8"))
        p.setBrush(bg)
        p.setPen(QPen(border, 2.2))
        p.drawRoundedRect(brect, 18, 18)

        # Pointer tail pointing left toward Mullah Nasreddin
        ty = by + bh * 0.54
        tail = QPolygonF([QPointF(bx + 2, ty - 10), QPointF(bx - 16, ty + 2), QPointF(bx + 2, ty + 12)])
        p.drawPolygon(tail)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRect(QRectF(bx, ty - 9, 4, 20))

        inner = brect.adjusted(16, 8, -16, -8)
        sf = QFont("Noto Sans", 9)
        sf.setBold(True)
        p.setFont(sf)
        speaker = "مُلَّا نَصْرُ الدِّينِ (جُحَا)" if self.lang == "ar" else "Mullah Nasreddin · جُحَا"
        p.setPen(QColor("#F59E0B") if (self._is_moral or is_dark) else QColor("#B45309"))
        p.drawText(QRectF(inner.left(), inner.top(), inner.width() - 56, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, speaker)

        if self._pulse_ticks > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#F59E0B") if (self._is_moral or is_dark) else QColor("#0F766E"))
            for i in range(5):
                amp = 0.35 + 0.65 * abs(math.sin(self._phase * 2.8 + i * 0.8))
                eh = 4.0 + 11.0 * amp
                p.drawRoundedRect(QRectF(inner.right() - 40 + i * 7, inner.top() + 9 - eh / 2.0, 4.0, eh), 2, 2)

        ar_text = self._bubble_ar or self.title_ar
        ar_pt = 19 if len(ar_text) < 46 else (16 if len(ar_text) < 82 else 14)
        af = QFont("Amiri", ar_pt)
        af.setBold(True)
        p.setFont(af)
        p.setPen(QColor("#FFFDF9") if is_dark else QColor("#1C1917"))
        ar_box = QRectF(inner.left(), inner.top() + 20, inner.width(), inner.height() - (48 if self.lang != "ar" else 22))
        p.drawText(ar_box, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, ar_text)

        if self.lang != "ar" and self._bubble_de:
            df = QFont("Noto Sans", 10)
            p.setFont(df)
            p.setPen(QColor("#CBD5E1") if is_dark else QColor("#57534E"))
            de_box = QRectF(inner.left(), inner.bottom() - 30, inner.width(), 30)
            p.drawText(de_box, Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, self._bubble_de)

    def _draw_nasreddin(self, p: QPainter, cx: float, base_y: float, is_speaking: bool, is_dark: bool) -> None:
        t = self._phase
        bob = math.sin(t * (2.6 if is_speaking else 1.2)) * (3.0 if is_speaking else 1.5)
        outline = QColor("#1C1917")

        # Subtle golden aura
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(245, 158, 11, 52 if is_speaking else 28))
        p.drawEllipse(QPointF(cx, base_y - 72 + bob), 54, 54)

        # Embroidered emerald & gold Kaftan robe
        p.setBrush(QColor("#0F766E"))
        p.setPen(QPen(outline, 2.0))
        p.drawRoundedRect(QRectF(cx - 30, base_y - 64 + bob * 0.5, 60, 50), 18, 18)
        # Gold kaftan trim stripe
        p.setPen(QPen(QColor("#F59E0B"), 4.0))
        p.drawLine(QPointF(cx, base_y - 62 + bob * 0.5), QPointF(cx, base_y - 16 + bob * 0.5))

        # Gesturing Storytelling Hand
        wave = math.sin(t * 4.2) * 8.0 if is_speaking else math.sin(t * 1.4) * 3.0
        shoulder = QPointF(cx + 26, base_y - 46 + bob * 0.5)
        hand = QPointF(cx + 46, base_y - 64 + wave)
        p.setPen(QPen(QColor("#0F766E"), 9.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(shoulder, hand)
        p.setPen(QPen(outline, 1.8))
        p.setBrush(QColor("#F1C49B"))
        p.drawEllipse(hand, 6.5, 6.5)

        # Head
        hy = base_y - 90 + bob
        p.setBrush(QColor("#F1C49B"))
        p.setPen(QPen(outline, 2.2))
        p.drawEllipse(QPointF(cx, hy), 26, 26)

        # Flowing friendly white beard
        p.setBrush(QColor("#F8FAFC"))
        p.setPen(QPen(outline, 1.8))
        beard = QPainterPath()
        beard.moveTo(cx - 22, hy + 4)
        beard.cubicTo(cx - 20, hy + 34, cx + 20, hy + 34, cx + 22, hy + 4)
        beard.cubicTo(cx + 10, hy + 12, cx - 10, hy + 12, cx - 22, hy + 4)
        p.drawPath(beard)

        # Iconic Tall White Turban (عِمَامَة) with warm red cap center
        p.setBrush(QColor("#B91C1C"))
        p.drawEllipse(QPointF(cx, hy - 28), 16, 12)
        p.setBrush(QColor("#FFFDF9"))
        p.setPen(QPen(outline, 2.0))
        p.drawRoundedRect(QRectF(cx - 32, hy - 36, 64, 24), 12, 12)
        p.setPen(QPen(QColor("#CBD5E1"), 1.6))
        p.drawArc(QRectF(cx - 26, hy - 33, 52, 18), 195 * 16, 150 * 16)

        # Blinking twinkling eyes
        blink = math.sin(t * 0.7) > 0.96
        for ex in (cx - 7, cx + 11):
            if blink:
                p.setPen(QPen(outline, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(QPointF(ex - 4, hy - 3), QPointF(ex + 4, hy - 3))
            else:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(outline)
                p.drawEllipse(QPointF(ex, hy - 3), 3.2, 3.8)
                p.setBrush(QColor("#FFFFFF"))
                p.drawEllipse(QPointF(ex + 1.0, hy - 4.2), 1.2, 1.2)

        # Mouth — animated lip-sync when narrating!
        mx, my = cx + 2, hy + 10
        if is_speaking:
            oh = 3.0 + 4.8 * abs(math.sin(t * 6.5))
            p.setPen(QPen(outline, 1.6))
            p.setBrush(QColor("#991B1B"))
            p.drawEllipse(QPointF(mx, my), 6.0, oh)
        else:
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(outline, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawArc(QRectF(mx - 7, my - 5, 14, 9), 205 * 16, 130 * 16)

        # Nameplate
        nf = QFont("Noto Sans", 9)
        nf.setBold(True)
        p.setFont(nf)
        nrect = QRectF(cx - 50, base_y - 12, 100, 18)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(15, 23, 42, 200) if is_dark else QColor(255, 253, 249, 230))
        p.drawRoundedRect(nrect, 9, 9)
        p.setPen(QColor("#FDE68A") if is_dark else QColor("#1C1917"))
        p.drawText(nrect, Qt.AlignmentFlag.AlignCenter, "جُحَا" if self.lang == "ar" else "Nasreddin")

    def _draw_donkey(self, p: QPainter, cx: float, base_y: float, is_dark: bool) -> None:
        t = self._phase
        bob = math.sin(t * 1.3 + 1.2) * 2.0
        ear_wiggle = math.sin(t * 2.6) * 5.0
        outline = QColor("#1C1917")
        fur = QColor("#94A3B8")
        muzzle = QColor("#E2E8F0")

        # Swishing tail on the right
        tail_sway = math.sin(t * 3.0) * 6.0
        p.setPen(QPen(QColor("#475569"), 3.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(QPointF(cx + 30, base_y - 44), QPointF(cx + 42, base_y - 26 + tail_sway))

        # Body & saddle blanket
        p.setBrush(fur)
        p.setPen(QPen(outline, 2.0))
        p.drawRoundedRect(QRectF(cx - 26, base_y - 54 + bob * 0.4, 58, 36), 16, 16)
        # Colorful saddle blanket
        p.setBrush(QColor("#B45309"))
        p.drawRoundedRect(QRectF(cx - 8, base_y - 55 + bob * 0.4, 26, 20), 6, 6)

        # Legs
        p.setPen(QPen(outline, 2.0))
        p.setBrush(fur.darker(110))
        for lx in (cx - 18, cx - 6, cx + 10, cx + 22):
            p.drawRoundedRect(QRectF(lx, base_y - 24, 7, 16), 3, 3)

        # Long cute wiggling donkey ears!
        hx, hy = cx - 22, base_y - 74 + bob
        p.setBrush(fur)
        p.setPen(QPen(outline, 1.8))
        ear1 = QPolygonF([QPointF(hx - 6, hy - 14), QPointF(hx - 14 - ear_wiggle * 0.4, hy - 44), QPointF(hx + 2, hy - 18)])
        ear2 = QPolygonF([QPointF(hx + 4, hy - 14), QPointF(hx + 12 + ear_wiggle * 0.4, hy - 44), QPointF(hx + 12, hy - 16)])
        p.drawPolygon(ear1)
        p.drawPolygon(ear2)

        # Head & light muzzle
        p.setBrush(fur)
        p.drawEllipse(QPointF(hx, hy), 20, 18)
        p.setBrush(muzzle)
        p.drawEllipse(QPointF(hx - 12, hy + 5), 11, 9)

        # Donkey eye (blinking)
        if math.sin(t * 0.6 + 2.5) > 0.96:
            p.setPen(QPen(outline, 2.0))
            p.drawLine(QPointF(hx - 8, hy - 4), QPointF(hx - 2, hy - 4))
        else:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(outline)
            p.drawEllipse(QPointF(hx - 5, hy - 4), 3.0, 3.5)
            p.setBrush(QColor("#FFFFFF"))
            p.drawEllipse(QPointF(hx - 6, hy - 5), 1.1, 1.1)

        # Friendly smile
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(outline, 1.8))
        p.drawArc(QRectF(hx - 18, hy + 4, 12, 7), 210 * 16, 120 * 16)

        # Nameplate
        nf = QFont("Noto Sans", 9)
        nf.setBold(True)
        p.setFont(nf)
        nrect = QRectF(cx - 46, base_y - 12, 92, 18)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(15, 23, 42, 200) if is_dark else QColor(255, 253, 249, 230))
        p.drawRoundedRect(nrect, 9, 9)
        p.setPen(QColor("#CBD5E1") if is_dark else QColor("#475569"))
        p.drawText(nrect, Qt.AlignmentFlag.AlignCenter, "حِمَارُ جُحَا" if self.lang == "ar" else "Esel")

    def _draw_prop_backdrop(self, p: QPainter, w: float, h: float, is_dark: bool) -> None:
        t = self._phase
        s = self.scene_id
        p.setPen(Qt.PenStyle.NoPen)

        if s in ("lantern", "moon_well", "stars_sky"):
            # Twinkling night stars
            for i, (rx, ry) in enumerate([(0.2, 0.2), (0.35, 0.14), (0.55, 0.18), (0.72, 0.16), (0.82, 0.28)]):
                tw = 0.45 + 0.55 * abs(math.sin(t * 1.8 + i * 1.3))
                p.setBrush(QColor(253, 230, 138, int(240 * tw)))
                p.drawEllipse(QPointF(w * rx, h * ry), 2.5 * tw + 1.2, 2.5 * tw + 1.2)
            if s == "lantern":
                # Glowing golden streetlamp beam
                p.setBrush(QColor(245, 158, 11, 35 + int(15 * math.sin(t * 2.0))))
                p.drawEllipse(QPointF(w * 0.22, 62), 48, 48)
                p.setBrush(QColor("#FBBF24"))
                p.drawEllipse(QPointF(w * 0.22, 58), 11, 14)
            elif s == "moon_well":
                p.setBrush(QColor("#FDE68A"))
                p.drawEllipse(QPointF(w * 0.78, 46), 20, 20)
        elif s in ("pot", "coins_soup", "coat_feast"):
            # Warm rising steam swirls / golden sparkles
            p.setPen(QPen(QColor(180, 83, 9, 95), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for i in range(4):
                sx = w * (0.22 + i * 0.18)
                path = QPainterPath(QPointF(sx, h - 30))
                for step in range(1, 5):
                    path.lineTo(sx + math.sin(t * 2.2 + i + step) * 8, h - 30 - step * 28)
                p.drawPath(path)
        elif s in ("tree_branch", "walnut_tree"):
            # Swaying foliage circles
            sw = math.sin(t * 1.1) * 5.0
            p.setBrush(QColor(15, 118, 110, 48))
            p.drawEllipse(QPointF(w * 0.24 + sw, 48), 54, 34)
            p.drawEllipse(QPointF(w * 0.76 - sw, 52), 50, 32)
        elif s == "court_judge":
            # Subtle decorative arches
            p.setPen(QPen(QColor(79, 70, 229, 45), 3.0))
            p.setBrush(Qt.BrushStyle.NoBrush)
            for ax in (w * 0.26, w * 0.50, w * 0.74):
                p.drawArc(QRectF(ax - 55, 22, 110, 140), 0, 180 * 16)
        else:
            # Sunny warm village hills
            p.setBrush(QColor(245, 158, 11, 45))
            p.drawEllipse(QPointF(w * 0.24, 48), 32, 32)
            p.setBrush(QColor("#F59E0B"))
            p.drawEllipse(QPointF(w * 0.24, 48), 16, 16)
            p.setBrush(QColor("#E3BC91"))
            p.drawEllipse(QPointF(w * 0.35, h + 20), 280, 74)
            p.setBrush(QColor("#D39E6A"))
            p.drawEllipse(QPointF(w * 0.72, h + 24), 260, 68)
