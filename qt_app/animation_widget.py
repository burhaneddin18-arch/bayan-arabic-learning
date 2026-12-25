"""
100 % Offline Live Qt6 Story Animation Widget for Bayan Level 2.
Renders 10 smooth, handcrafted vector scenes matching the 10 story themes using QPainter + QTimer,
plus live acoustic equalizer waves and floating Arabic word banners when audio plays.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
)
from PySide6.QtWidgets import QWidget


SCENE_PALETTES: dict[str, tuple[str, str, str]] = {
    "morning_sun": ("#FCEBD2", "#F7D9B4", "#B45309"),
    "cozy_home": ("#F5E7D6", "#EAD5BC", "#9A3412"),
    "study_desk": ("#E8F2F0", "#D5E8E4", "#0F766E"),
    "cafe_market": ("#F9E6D2", "#F1D2B4", "#B45309"),
    "nature_weather": ("#E3F1EE", "#CBE5DF", "#0F766E"),
    "animals_fable": ("#F8E8CC", "#EED2A4", "#9A3412"),
    "city_travel": ("#E6EDF8", "#D2E0F5", "#1D4ED8"),
    "modern_tech": ("#E4EEF8", "#CEDFF4", "#1D4ED8"),
    "sport_health": ("#E4F3EC", "#C9E8D9", "#0F766E"),
    "culture_night": ("#1E293B", "#0F172A", "#F59E0B"),
}


class StoryAnimationWidget(QWidget):
    """Smooth 30fps offline animated scene banner for Bayan Level-2 mini-stories."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.scene_id: str = "morning_sun"
        self.title_ar: str = "صَبَاحٌ مُشْرِقٌ"
        self.subtitle: str = "Ein sonniger Morgen"
        self.badge_text: str = "A1+"
        self._phase: float = 0.0
        self._playing: bool = True
        self._pulse_ticks: int = 0
        self._spoken_text: str = ""

        self.setMinimumHeight(168)
        self.setMaximumHeight(196)

        self._timer = QTimer(self)
        self._timer.setInterval(33)  # ~30 FPS
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_scene(
        self,
        scene_id: str,
        title_ar: str,
        subtitle: str,
        badge_text: str = "",
    ) -> None:
        self.scene_id = scene_id if scene_id in SCENE_PALETTES else "morning_sun"
        self.title_ar = title_ar
        self.subtitle = subtitle
        self.badge_text = badge_text
        self._pulse_ticks = 0
        self._spoken_text = ""
        self.update()

    def trigger_audio_pulse(self, spoken_ar: str = "") -> None:
        """Animate acoustic wave bars & floating Arabic highlight while speaking."""
        self._spoken_text = spoken_ar.strip()
        self._pulse_ticks = 75  # ~2.5 seconds of lively pulse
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

    def _tick(self) -> None:
        self._phase += 0.055
        if self._phase > math.tau * 100:
            self._phase = 0.0
        if self._pulse_ticks > 0:
            self._pulse_ticks -= 1
            if self._pulse_ticks == 0:
                self._spoken_text = ""
        self.update()

    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        w = float(self.width())
        h = float(self.height())
        rect = QRectF(0.5, 0.5, w - 1.0, h - 1.0)

        clip = QPainterPath()
        clip.addRoundedRect(rect, 18.0, 18.0)
        p.setClipPath(clip)

        top_col, bot_col, accent_hex = SCENE_PALETTES.get(self.scene_id, SCENE_PALETTES["morning_sun"])
        is_dark = self.scene_id == "culture_night"

        grad = QLinearGradient(0, 0, w, h)
        grad.setColorAt(0.0, QColor(top_col))
        grad.setColorAt(1.0, QColor(bot_col))
        p.fillRect(rect, grad)

        # Draw scene-specific animated artwork in the left/background canvas
        self._draw_scene(p, w, h, QColor(accent_hex))

        # Subtle readability veil on the right side for the Arabic story title
        veil = QLinearGradient(w * 0.35, 0, w, 0)
        if is_dark:
            veil.setColorAt(0.0, QColor(15, 23, 42, 0))
            veil.setColorAt(0.55, QColor(15, 23, 42, 165))
            veil.setColorAt(1.0, QColor(15, 23, 42, 220))
        else:
            veil.setColorAt(0.0, QColor(255, 253, 249, 0))
            veil.setColorAt(0.52, QColor(255, 253, 249, 175))
            veil.setColorAt(1.0, QColor(255, 253, 249, 235))
        p.fillRect(rect, veil)

        # Story title & subtitle overlay on the right side
        text_rect = QRectF(w * 0.42, 14, w * 0.54, h - 28)
        ink_main = QColor("#FFFDF9") if is_dark else QColor("#1C1917")
        ink_sub = QColor("#CBD5E1") if is_dark else QColor("#57534E")

        if self.badge_text:
            badge_bg = QColor(245, 158, 11, 45) if is_dark else QColor(180, 83, 9, 25)
            badge_fg = QColor("#FDE68A") if is_dark else QColor(accent_hex)
            bf = QFont("Noto Sans", 9)
            bf.setBold(True)
            p.setFont(bf)
            bw = max(56.0, p.fontMetrics().horizontalAdvance(self.badge_text) + 20.0)
            brect = QRectF(text_rect.right() - bw, text_rect.top(), bw, 22)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(badge_bg)
            p.drawRoundedRect(brect, 11, 11)
            p.setPen(badge_fg)
            p.drawText(brect, Qt.AlignmentFlag.AlignCenter, self.badge_text)

        ar_font = QFont("Amiri", 26)
        ar_font.setBold(True)
        p.setFont(ar_font)
        p.setPen(ink_main)
        title_box = QRectF(text_rect.left(), text_rect.top() + 26, text_rect.width(), 54)
        p.drawText(title_box, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, self.title_ar)

        sub_font = QFont("Noto Sans", 11)
        sub_font.setBold(True)
        p.setFont(sub_font)
        p.setPen(ink_sub)
        sub_box = QRectF(text_rect.left(), text_rect.top() + 82, text_rect.width(), 24)
        p.drawText(sub_box, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, self.subtitle)

        # Acoustic equalizer + spoken word pill when audio pulse is active
        if self._pulse_ticks > 0:
            self._draw_audio_pulse(p, text_rect, is_dark, QColor(accent_hex))

        p.setClipping(False)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#334155") if is_dark else QColor("#E5DDD0"), 1.3))
        p.drawRoundedRect(rect, 18.0, 18.0)

    def _draw_audio_pulse(self, p: QPainter, text_rect: QRectF, is_dark: bool, accent: QColor) -> None:
        pill_h = 34.0
        pill_w = min(text_rect.width(), 340.0)
        pill = QRectF(text_rect.right() - pill_w, text_rect.bottom() - pill_h + 2, pill_w, pill_h)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(15, 118, 110, 225) if not is_dark else QColor(245, 158, 11, 225))
        p.drawRoundedRect(pill, 12, 12)

        # Animated equalizer bars on the left of the pill
        bar_col = QColor("#FFFFFF") if not is_dark else QColor("#0F172A")
        p.setBrush(bar_col)
        for i in range(6):
            amp = 0.35 + 0.65 * abs(math.sin(self._phase * 2.4 + i * 0.75))
            bh = 6.0 + 14.0 * amp
            bx = pill.left() + 14 + i * 7
            by = pill.center().y() - bh / 2.0
            p.drawRoundedRect(QRectF(bx, by, 4.0, bh), 2, 2)

        if self._spoken_text:
            sf = QFont("Amiri", 14)
            sf.setBold(True)
            p.setFont(sf)
            p.setPen(bar_col)
            spoken_box = QRectF(pill.left() + 64, pill.top(), pill.width() - 78, pill.height())
            clipped = self._spoken_text if len(self._spoken_text) <= 34 else self._spoken_text[:33] + "…"
            p.drawText(spoken_box, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, clipped)

    def _draw_scene(self, p: QPainter, w: float, h: float, accent: QColor) -> None:
        t = self._phase
        scene = self.scene_id

        if scene == "morning_sun":
            # Soft rolling hills
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#E5BE94"))
            p.drawEllipse(QPointF(w * 0.16, h + 12), 180, 72)
            p.setBrush(QColor("#D39E6A"))
            p.drawEllipse(QPointF(w * 0.38, h + 22), 160, 64)

            # Pulsing morning sun with rotating rays
            sun_x = 95.0
            sun_y = 66.0 + math.sin(t * 0.7) * 5.0
            p.setBrush(QColor(245, 158, 11, 45))
            p.drawEllipse(QPointF(sun_x, sun_y), 44 + math.sin(t * 1.4) * 4, 44 + math.sin(t * 1.4) * 4)
            p.setPen(QPen(QColor("#D97706"), 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for i in range(10):
                ang = t * 0.35 + i * (math.tau / 10.0)
                p.drawLine(
                    QPointF(sun_x + math.cos(ang) * 28, sun_y + math.sin(ang) * 28),
                    QPointF(sun_x + math.cos(ang) * 38, sun_y + math.sin(ang) * 38),
                )
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#F59E0B"))
            p.drawEllipse(QPointF(sun_x, sun_y), 22, 22)

            # Drifting cloud
            cx = 165.0 + math.sin(t * 0.45) * 26.0
            self._draw_cloud(p, cx, 42.0, 0.85, QColor(255, 253, 249, 215))

            # Warm steaming coffee cup on foreground sill
            self._draw_coffee_cup(p, 215.0, h - 46.0, t)

        elif scene == "cozy_home":
            # Garden ground
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#CBDCC8"))
            p.drawEllipse(QPointF(170, h + 16), 220, 65)

            # Warm Mediterranean house with arched door & glowing window
            hx, hy = 80.0, h - 102.0
            p.setBrush(QColor("#FFFDF9"))
            p.setPen(QPen(QColor("#D6C7B6"), 1.5))
            p.drawRoundedRect(QRectF(hx, hy + 26, 112, 66), 6, 6)
            # Terracotta roof
            roof = QPolygonF([QPointF(hx - 10, hy + 28), QPointF(hx + 56, hy - 8), QPointF(hx + 122, hy + 28)])
            p.setBrush(QColor("#B45309"))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawPolygon(roof)
            # Arched door
            p.setBrush(QColor("#0F766E"))
            p.drawRoundedRect(QRectF(hx + 44, hy + 52, 24, 40), 10, 10)
            # Glowing windows (gentle warm flicker)
            glow = 185 + int(40 * math.sin(t * 1.4))
            p.setBrush(QColor(245, 158, 11, glow))
            p.drawRoundedRect(QRectF(hx + 14, hy + 46, 20, 20), 4, 4)
            p.drawRoundedRect(QRectF(hx + 78, hy + 46, 20, 20), 4, 4)

            # Swaying tree next to house
            sway = math.sin(t * 0.9) * 5.0
            p.setBrush(QColor("#92400E"))
            p.drawRoundedRect(QRectF(232, h - 62, 10, 44), 4, 4)
            p.setBrush(QColor("#0F766E"))
            p.drawEllipse(QPointF(237 + sway, h - 78), 26, 24)
            p.setBrush(QColor("#14B8A6"))
            p.drawEllipse(QPointF(228 + sway, h - 84), 16, 14)

            # Drifting heart / welcome sparkles
            for i in range(3):
                yy = (h - 90) - ((t * 16 + i * 24) % 58)
                xx = hx + 56 + math.sin(t + i * 2.0) * 14
                alpha = max(0, int(200 * (1.0 - ((h - 90 - yy) / 58.0))))
                p.setBrush(QColor(180, 83, 9, alpha))
                p.drawEllipse(QPointF(xx, yy), 4.0, 4.0)

        elif scene == "study_desk":
            # Desk edge
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#D6C2A8"))
            p.drawRect(QRectF(0, h - 34, w * 0.55, 34))

            # Open Arabic book with animated turning page
            bx, by = 78.0, h - 92.0
            p.setBrush(QColor("#0F766E"))
            p.drawRoundedRect(QRectF(bx - 6, by + 18, 132, 48), 8, 8)
            p.setBrush(QColor("#FFFDF9"))
            p.setPen(QPen(QColor("#CBD5E1"), 1.2))
            p.drawRoundedRect(QRectF(bx, by + 12, 58, 48), 5, 5)
            p.drawRoundedRect(QRectF(bx + 62, by + 12, 58, 48), 5, 5)

            # Flipping page arc
            flip = (math.sin(t * 1.1) + 1.0) / 2.0  # 0..1
            page_x = bx + 60 - flip * 54
            p.setBrush(QColor(255, 253, 249, 235))
            p.drawRoundedRect(QRectF(page_x, by + 8 - math.sin(flip * math.pi) * 10, 54, 48), 4, 4)

            # Floating Arabic letters rising from book
            letters = ["أ", "ب", "ق", "م", "ع"]
            lf = QFont("Amiri", 16)
            lf.setBold(True)
            p.setFont(lf)
            for idx, ch in enumerate(letters):
                prog = ((t * 0.25) + idx * 0.2) % 1.0
                lx = bx + 18 + idx * 24 + math.sin(t + idx) * 6
                ly = by + 4 - prog * 56
                alpha = int(220 * math.sin(prog * math.pi))
                p.setPen(QColor(15, 118, 110, alpha))
                p.drawText(QPointF(lx, ly), ch)

            # Moving calligraphy pen
            px = 232.0 + math.sin(t * 1.6) * 10.0
            py = h - 70.0 + math.cos(t * 1.6) * 5.0
            p.setPen(QPen(QColor("#B45309"), 5.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(px, py), QPointF(px + 26, py - 32))

        elif scene == "cafe_market":
            # Striped market awning
            stripe_w = 28.0
            for i in range(11):
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor("#B45309") if i % 2 == 0 else QColor("#FFFDF9"))
                p.drawRoundedRect(QRectF(12 + i * stripe_w, -6, stripe_w, 34), 6, 6)

            # Basket of warm fruits (apples, pomegranate, figs)
            p.setBrush(QColor("#C28A53"))
            p.drawRoundedRect(QRectF(56, h - 58, 96, 36), 12, 12)
            bob = math.sin(t * 1.3) * 2.5
            p.setBrush(QColor("#DC2626"))
            p.drawEllipse(QPointF(80, h - 62 + bob), 14, 13)
            p.setBrush(QColor("#F59E0B"))
            p.drawEllipse(QPointF(104, h - 65 - bob), 14, 14)
            p.setBrush(QColor("#16A34A"))
            p.drawEllipse(QPointF(128, h - 62 + bob), 13, 13)

            # Steaming Arabic tea / coffee cup
            self._draw_coffee_cup(p, 210.0, h - 48.0, t)

        elif scene == "nature_weather":
            # Soft hills
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#86C5B8"))
            p.drawEllipse(QPointF(120, h + 18), 210, 66)
            p.setBrush(QColor("#0F766E"))
            p.drawEllipse(QPointF(260, h + 28), 180, 58)

            # Two clouds drifting
            c1x = 92.0 + math.sin(t * 0.45) * 18.0
            c2x = 210.0 + math.cos(t * 0.4) * 20.0
            self._draw_cloud(p, c1x, 42.0, 0.9, QColor("#FFFDF9"))
            self._draw_cloud(p, c2x, 54.0, 0.72, QColor(255, 253, 249, 215))

            # Falling gentle raindrops
            p.setPen(QPen(QColor("#1D4ED8"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for i in range(9):
                rx = 58.0 + i * 24.0
                ry = 68.0 + ((t * 48.0 + i * 19.0) % 78.0)
                p.drawLine(QPointF(rx, ry), QPointF(rx - 3.0, ry + 10.0))

            # Swaying olive sapling
            sway = math.sin(t * 1.1) * 6.0
            p.setPen(QPen(QColor("#78350F"), 4.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(268, h - 18), QPointF(268 + sway * 0.4, h - 62))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#0F766E"))
            p.drawEllipse(QPointF(268 + sway, h - 74), 22, 18)

        elif scene == "animals_fable":
            # Warm desert dunes
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#E6BA7E"))
            p.drawEllipse(QPointF(95, h + 24), 210, 72)
            p.setBrush(QColor("#D49B54"))
            p.drawEllipse(QPointF(265, h + 30), 200, 66)

            # Warm sun
            p.setBrush(QColor("#F59E0B"))
            p.drawEllipse(QPointF(82, 48), 20, 20)

            # Swaying palm tree
            sway = math.sin(t * 0.85) * 6.0
            p.setPen(QPen(QColor("#78350F"), 6.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(236, h - 16), QPointF(242 + sway * 0.5, h - 86))
            p.setPen(QPen(QColor("#15803D"), 4.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            top = QPointF(242 + sway * 0.5, h - 86)
            for dx, dy in [(-28, -4), (-22, -18), (0, -22), (24, -16), (28, -2)]:
                p.drawLine(top, QPointF(top.x() + dx + sway * 0.3, top.y() + dy))

            # Animated soaring birds
            p.setPen(QPen(QColor("#78350F"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for i in range(3):
                bx = 60.0 + ((t * 28.0 + i * 75.0) % 240.0)
                by = 46.0 + i * 16.0 + math.sin(t * 2.2 + i) * 6.0
                wing = math.sin(t * 4.5 + i) * 5.0
                p.drawLine(QPointF(bx - 8, by + wing), QPointF(bx, by))
                p.drawLine(QPointF(bx, by), QPointF(bx + 8, by + wing))

        elif scene == "city_travel":
            # City skyline silhouette
            p.setPen(Qt.PenStyle.NoPen)
            buildings = [(34, 62, 34), (74, 88, 38), (118, 54, 30), (154, 96, 42), (202, 70, 34), (242, 82, 36)]
            for bx, bh, bw in buildings:
                p.setBrush(QColor("#93B4E8"))
                p.drawRoundedRect(QRectF(bx, h - 38 - bh, bw, bh), 5, 5)
                # Tiny windows
                p.setBrush(QColor("#FFFDF9"))
                for wy in range(int(h - 30 - bh), int(h - 46), 14):
                    p.drawRect(QRectF(bx + 7, wy, 6, 6))
                    p.drawRect(QRectF(bx + bw - 13, wy, 6, 6))

            # Rail track
            p.setBrush(QColor("#64748B"))
            p.drawRect(QRectF(0, h - 26, w * 0.65, 6))

            # Gliding modern express train
            tx = -90.0 + ((t * 58.0) % 420.0)
            p.setBrush(QColor("#1D4ED8"))
            p.drawRoundedRect(QRectF(tx, h - 54, 118, 28), 10, 10)
            p.setBrush(QColor("#DBEAFE"))
            for wx in (14, 38, 62, 86):
                p.drawRoundedRect(QRectF(tx + wx, h - 48, 16, 11), 3, 3)

        elif scene == "modern_tech":
            # Modern sleek laptop
            lx, ly = 96.0, h - 108.0
            p.setPen(QPen(QColor("#1E3A8A"), 2.0))
            p.setBrush(QColor("#1E293B"))
            p.drawRoundedRect(QRectF(lx, ly, 124, 72), 10, 10)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#38BDF8"))
            p.drawRoundedRect(QRectF(lx + 8, ly + 8, 108, 56), 5, 5)
            # Base
            p.setBrush(QColor("#475569"))
            p.drawRoundedRect(QRectF(lx - 14, ly + 72, 152, 10), 5, 5)

            # Animated typing code / Arabic chat bars inside screen
            p.setBrush(QColor("#FFFDF9"))
            for row in range(3):
                bar_w = 34.0 + 46.0 * (0.5 + 0.5 * math.sin(t * 1.8 + row * 1.4))
                p.drawRoundedRect(QRectF(lx + 18, ly + 18 + row * 14, bar_w, 7), 3, 3)

            # Pulsing signal / Wi-Fi arcs above laptop
            cx, cy = lx + 62, ly - 8
            for i in range(3):
                rad = 14.0 + i * 11.0 + (math.sin(t * 2.0 - i * 0.7) * 2.5)
                alpha = int(190 - i * 45)
                p.setPen(QPen(QColor(29, 78, 216, alpha), 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawArc(QRectF(cx - rad, cy - rad, rad * 2, rad * 2), 35 * 16, 110 * 16)

        elif scene == "sport_health":
            # Green stadium / park turf
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#A7DEC4"))
            p.drawRect(QRectF(0, h - 38, w * 0.65, 38))

            # Bouncing ball with shadow
            bounce = abs(math.sin(t * 2.3))
            bx = 94.0 + math.sin(t * 0.75) * 42.0
            by = (h - 52.0) - bounce * 62.0
            shadow_w = 26.0 - bounce * 10.0
            p.setBrush(QColor(15, 118, 110, 55))
            p.drawEllipse(QPointF(bx, h - 34), shadow_w, 5.5)
            p.setBrush(QColor("#FFFDF9"))
            p.setPen(QPen(QColor("#0F766E"), 2.4))
            p.drawEllipse(QPointF(bx, by), 18, 18)
            p.setBrush(QColor("#0F766E"))
            p.drawEllipse(QPointF(bx, by), 6, 6)

            # Live heart-rate / energy wave
            p.setPen(QPen(QColor("#0F766E"), 2.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setBrush(Qt.BrushStyle.NoBrush)
            wave = QPainterPath(QPointF(170, h - 78))
            for i in range(1, 36):
                wx = 170 + i * 3.4
                wy = (h - 78) + math.sin(t * 2.4 + i * 0.55) * 14.0
                wave.lineTo(wx, wy)
            p.drawPath(wave)

        elif scene == "culture_night":
            # Twinkling golden stars
            p.setPen(Qt.PenStyle.NoPen)
            stars = [(42, 34), (96, 22), (146, 52), (196, 28), (242, 62), (74, 82), (274, 34)]
            for idx, (sx, sy) in enumerate(stars):
                tw = 0.45 + 0.55 * abs(math.sin(t * 1.5 + idx * 1.1))
                p.setBrush(QColor(253, 230, 138, int(255 * tw)))
                r = 2.0 + 2.4 * tw
                p.drawEllipse(QPointF(sx, sy), r, r)

            # Crescent moon (Hilal)
            mx, my = 86.0, 62.0 + math.sin(t * 0.6) * 3.0
            p.setBrush(QColor("#FBBF24"))
            p.drawEllipse(QPointF(mx, my), 24, 24)
            p.setBrush(QColor("#172235"))
            p.drawEllipse(QPointF(mx + 10, my - 4), 21, 21)

            # Swaying Moroccan Fanous lantern
            sway = math.sin(t * 1.05) * 8.0
            lx, ly = 205.0 + sway, 58.0
            p.setPen(QPen(QColor("#F59E0B"), 2.0))
            p.drawLine(QPointF(205.0, 0.0), QPointF(lx, ly))
            # Glow halo
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(245, 158, 11, 50 + int(25 * math.sin(t * 2.2))))
            p.drawEllipse(QPointF(lx, ly + 28), 38, 38)
            # Lantern body
            p.setBrush(QColor("#F59E0B"))
            p.drawRoundedRect(QRectF(lx - 14, ly + 8, 28, 38), 7, 7)
            p.setBrush(QColor("#FEF3C7"))
            p.drawRoundedRect(QRectF(lx - 8, ly + 14, 16, 24), 4, 4)

    def _draw_cloud(self, p: QPainter, x: float, y: float, scale: float, color: QColor) -> None:
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color)
        p.drawEllipse(QPointF(x, y), 24 * scale, 15 * scale)
        p.drawEllipse(QPointF(x - 18 * scale, y + 4 * scale), 16 * scale, 12 * scale)
        p.drawEllipse(QPointF(x + 20 * scale, y + 4 * scale), 17 * scale, 12 * scale)

    def _draw_coffee_cup(self, p: QPainter, x: float, y: float, t: float) -> None:
        # Cup body
        p.setPen(QPen(QColor("#92400E"), 2.0))
        p.setBrush(QColor("#FFFDF9"))
        p.drawRoundedRect(QRectF(x, y, 36, 28), 7, 7)
        # Handle
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawArc(QRectF(x + 30, y + 5, 14, 16), -90 * 16, 180 * 16)
        # Rising gentle steam ribbons
        p.setPen(QPen(QColor(180, 83, 9, 145), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for i in range(3):
            sx = x + 9 + i * 9
            path = QPainterPath(QPointF(sx, y - 4))
            for step in range(1, 5):
                wy = y - 4 - step * 7
                wx = sx + math.sin(t * 2.2 + i * 1.3 + step * 0.9) * 4.5
                path.lineTo(wx, wy)
            p.drawPath(path)
