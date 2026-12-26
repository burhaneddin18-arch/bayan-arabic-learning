"""
100 % Offline Animated Comic Conversation Stage for Bayan Level 2 (v5.0.0).
Features:
- 10 animated thematic backdrops (sun, house, study, café, nature, desert, city, tech, sport, night)
- Two expressive comic characters with blinking eyes, waving/gesturing arms, glasses/beards,
  and live lip-sync mouth movement when speaking
- Crisp comic speech bubbles pointing directly to the active speaker (Arabic + German)
- Golden proverb highlight banner when a famous Arabic saying is spoken
- Live acoustic equalizer inside the comic panel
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


SCENE_PALETTES: dict[str, tuple[str, str, str]] = {
    "morning_sun": ("#FCEBD2", "#F5D4A9", "#B45309"),
    "cozy_home": ("#F5E7D6", "#E8CFB3", "#9A3412"),
    "study_desk": ("#E5F3F0", "#CBE5DF", "#0F766E"),
    "cafe_market": ("#F9E6D2", "#EFCAA4", "#B45309"),
    "nature_weather": ("#DFF0EC", "#C0E1D9", "#0F766E"),
    "animals_fable": ("#F8E6C6", "#ECC993", "#9A3412"),
    "city_travel": ("#E3ECF9", "#C8DCF5", "#1D4ED8"),
    "modern_tech": ("#E2EDF9", "#C6DBF5", "#1D4ED8"),
    "sport_health": ("#E0F3EA", "#C1E7D5", "#0F766E"),
    "culture_night": ("#1E293B", "#0F172A", "#F59E0B"),
}

DEFAULT_CAST = {
    "a": {"id": "karim", "ar": "كَرِيم", "de": "Karim", "shirt": "#B45309", "hair": "#292524", "skin": "#F1C7A3", "style": "boy"},
    "b": {"id": "sara", "ar": "سَارَة", "de": "Sara", "shirt": "#0F766E", "hair": "#44403C", "skin": "#F5D0B0", "style": "girl"},
}


class StoryAnimationWidget(QWidget):
    """Animated Comic Stage with two lip-syncing characters, comic speech bubbles & 10 backdrops."""

    clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.scene_id: str = "morning_sun"
        self.title_ar: str = "صَبَاحٌ مُشْرِقٌ"
        self.subtitle: str = "Ein sonniger Morgen"
        self.badge_text: str = "#01 · A1+"
        self.cast: dict[str, dict[str, Any]] = DEFAULT_CAST
        self.lang: str = "de"

        # Active comic dialogue state
        self._active_side: str = "left"  # "left" | "right" | ""
        self._bubble_ar: str = ""
        self._bubble_de: str = ""
        self._speaker_label: str = ""
        self._emotion: str = "smile"
        self._is_proverb: bool = False

        self._phase: float = 0.0
        self._playing: bool = True
        self._pulse_ticks: int = 0
        self._spoken_text: str = ""

        self.setMinimumHeight(214)
        self.setMaximumHeight(240)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._timer = QTimer(self)
        self._timer.setInterval(33)  # ~30 FPS
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.update()

    def set_cast(self, cast: dict[str, dict[str, Any]] | None) -> None:
        self.cast = cast if cast and "a" in cast and "b" in cast else DEFAULT_CAST
        self.update()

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
        self._bubble_ar = title_ar
        self._bubble_de = subtitle
        self._active_side = "left"
        self._emotion = "wave"
        self._is_proverb = False
        self._speaker_label = ""
        self.update()

    def set_comic_turn(
        self,
        *,
        side: str,
        speaker_ar: str,
        speaker_de: str,
        text_ar: str,
        text_de: str,
        emotion: str = "smile",
        is_proverb: bool = False,
        speaking_ticks: int = 110,
    ) -> None:
        """Display a live comic speech bubble pointing to the speaking character with lip-sync."""
        self._active_side = side if side in ("left", "right") else "left"
        self._speaker_label = speaker_ar if self.lang == "ar" else f"{speaker_de} · {speaker_ar}"
        self._bubble_ar = text_ar
        self._bubble_de = text_de
        self._emotion = emotion
        self._is_proverb = is_proverb
        self._spoken_text = text_ar
        self._pulse_ticks = speaking_ticks
        self.update()

    def trigger_audio_pulse(self, spoken_ar: str = "", side: str | None = None) -> None:
        self._spoken_text = spoken_ar.strip()
        if spoken_ar.strip() and not self._bubble_ar:
            self._bubble_ar = spoken_ar.strip()
        if side in ("left", "right"):
            self._active_side = side
        self._pulse_ticks = 90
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
            if self._pulse_ticks == 0:
                self._spoken_text = ""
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

        top_col, bot_col, accent_hex = SCENE_PALETTES.get(self.scene_id, SCENE_PALETTES["morning_sun"])
        is_dark = self.scene_id == "culture_night"

        grad = QLinearGradient(0, 0, w, h)
        grad.setColorAt(0.0, QColor(top_col))
        grad.setColorAt(1.0, QColor(bot_col))
        p.fillRect(rect, QBrush(grad))

        # 1. Animated thematic backdrop
        self._draw_scene_backdrop(p, w, h)

        # Ground stage strip so comic characters stand cleanly on a subtle floor
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(15, 23, 42, 95) if is_dark else QColor(120, 82, 48, 36))
        p.drawRect(QRectF(0, h - 28, w, 28))

        # 2. Top-left & Top-right comic header badges
        self._draw_top_badges(p, w, is_dark, QColor(accent_hex))

        # 3. Two animated comic characters (Left = Character A, Right = Character B)
        char_a = self.cast["a"]
        char_b = self.cast["b"]
        speaking_left = self._pulse_ticks > 0 and self._active_side == "left"
        speaking_right = self._pulse_ticks > 0 and self._active_side == "right"

        self._draw_comic_character(
            p,
            cx=78.0,
            base_y=h - 14.0,
            spec=char_a,
            facing_right=True,
            is_speaking=speaking_left,
            is_active=(self._active_side == "left"),
            emotion=self._emotion if self._active_side == "left" else "listen",
            is_dark=is_dark,
        )
        self._draw_comic_character(
            p,
            cx=w - 78.0,
            base_y=h - 14.0,
            spec=char_b,
            facing_right=False,
            is_speaking=speaking_right,
            is_active=(self._active_side == "right"),
            emotion=self._emotion if self._active_side == "right" else "listen",
            is_dark=is_dark,
        )

        # 4. Center Comic Speech Bubble pointing to active speaker!
        self._draw_speech_bubble(p, w, h, is_dark, QColor(accent_hex))

        # Crisp comic panel outer frame (IMPORTANT: NoBrush so it never fills over the scene!)
        p.setClipping(False)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#F59E0B") if self._is_proverb else (QColor("#334155") if is_dark else QColor("#D8CCB8")), 2.0))
        p.drawRoundedRect(rect, 18.0, 18.0)

    def _draw_top_badges(self, p: QPainter, w: float, is_dark: bool, accent: QColor) -> None:
        bf = QFont("Noto Sans", 9)
        bf.setBold(True)
        p.setFont(bf)

        if self.badge_text:
            bw = max(72.0, p.fontMetrics().horizontalAdvance(self.badge_text) + 18.0)
            brect = QRectF(14, 10, bw, 22)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(245, 158, 11, 55) if is_dark else QColor(255, 253, 249, 215))
            p.drawRoundedRect(brect, 11, 11)
            p.setPen(QColor("#FDE68A") if is_dark else accent)
            p.drawText(brect, Qt.AlignmentFlag.AlignCenter, self.badge_text)

        # Comic mode indicator pill on top-right
        tag = "★ حِكْمَة وَمَثَل" if (self._is_proverb and self.lang == "ar") else (
            "★ Berühmter Spruch" if self._is_proverb else ("كُومِيك تَفَاعُلِيّ" if self.lang == "ar" else "Comic-Dialog")
        )
        tw = max(88.0, p.fontMetrics().horizontalAdvance(tag) + 20.0)
        trect = QRectF(w - tw - 14, 10, tw, 22)
        p.setPen(Qt.PenStyle.NoPen)
        if self._is_proverb:
            p.setBrush(QColor("#D97706"))
            p.drawRoundedRect(trect, 11, 11)
            p.setPen(QColor("#FFFFFF"))
        else:
            p.setBrush(QColor(15, 118, 110, 210))
            p.drawRoundedRect(trect, 11, 11)
            p.setPen(QColor("#FFFFFF"))
        p.drawText(trect, Qt.AlignmentFlag.AlignCenter, tag)

    def _draw_speech_bubble(self, p: QPainter, w: float, h: float, is_dark: bool, accent: QColor) -> None:
        bx = 152.0
        bw = max(240.0, w - 304.0)
        by = 38.0
        bh = h - 66.0
        brect = QRectF(bx, by, bw, bh)

        # Bubble shadow
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 48 if is_dark else 24))
        p.drawRoundedRect(brect.translated(2, 4), 18, 18)

        # Bubble fill & border
        if self._is_proverb:
            bg = QColor("#FFFBEB") if not is_dark else QColor("#292524")
            border_col = QColor("#D97706")
        else:
            bg = QColor("#FFFDF9") if not is_dark else QColor("#1E293B")
            border_col = QColor("#0F766E") if self._pulse_ticks > 0 else (QColor("#475569") if is_dark else QColor("#D6C7B6"))

        p.setBrush(bg)
        p.setPen(QPen(border_col, 2.2))
        p.drawRoundedRect(brect, 18, 18)

        # Comic pointer tail toward active speaker
        tail_y = by + bh * 0.54
        if self._active_side == "left":
            tail = QPolygonF([QPointF(bx + 2, tail_y - 10), QPointF(bx - 16, tail_y + 2), QPointF(bx + 2, tail_y + 12)])
        else:
            tail = QPolygonF([QPointF(bx + bw - 2, tail_y - 10), QPointF(bx + bw + 16, tail_y + 2), QPointF(bx + bw - 2, tail_y + 12)])
        p.setBrush(bg)
        p.setPen(QPen(border_col, 2.0))
        p.drawPolygon(tail)
        # Cover seam between tail and bubble
        p.setPen(Qt.PenStyle.NoPen)
        if self._active_side == "left":
            p.drawRect(QRectF(bx, tail_y - 9, 4, 20))
        else:
            p.drawRect(QRectF(bx + bw - 4, tail_y - 9, 4, 20))

        # Speaker name + equalizer header inside bubble
        inner = brect.adjusted(16, 8, -16, -8)
        sf = QFont("Noto Sans", 9)
        sf.setBold(True)
        p.setFont(sf)
        speaker_txt = self._speaker_label or (
            self.cast["a"]["ar"] if self._active_side == "left" else self.cast["b"]["ar"]
        )
        p.setPen(QColor("#D97706") if self._is_proverb else (QColor("#38BDF8") if is_dark else QColor("#0F766E")))
        p.drawText(QRectF(inner.left(), inner.top(), inner.width() - 60, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, speaker_txt)

        # Equalizer bars on top-right of bubble when audio is active
        if self._pulse_ticks > 0:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#D97706") if self._is_proverb else QColor("#0F766E"))
            for i in range(5):
                amp = 0.35 + 0.65 * abs(math.sin(self._phase * 2.8 + i * 0.8))
                eh = 4.0 + 11.0 * amp
                ex = inner.right() - 40 + i * 7
                ey = inner.top() + 9 - eh / 2.0
                p.drawRoundedRect(QRectF(ex, ey, 4.0, eh), 2, 2)

        # Main Arabic text (big, crisp, wrapped cleanly)
        ar_text = self._bubble_ar or self.title_ar
        ar_pt = 19 if len(ar_text) < 42 else (16 if len(ar_text) < 75 else 14)
        af = QFont("Amiri", ar_pt)
        af.setBold(True)
        p.setFont(af)
        p.setPen(QColor("#FFFDF9") if is_dark else QColor("#1C1917"))
        ar_box = QRectF(inner.left(), inner.top() + 20, inner.width(), inner.height() - (46 if self.lang != "ar" else 22))
        p.drawText(
            ar_box,
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
            ar_text,
        )

        # German subtitle underneath in DE mode
        if self.lang != "ar" and self._bubble_de:
            df = QFont("Noto Sans", 10)
            p.setFont(df)
            p.setPen(QColor("#CBD5E1") if is_dark else QColor("#57534E"))
            de_box = QRectF(inner.left(), inner.bottom() - 28, inner.width(), 28)
            p.drawText(
                de_box,
                Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
                self._bubble_de,
            )

    def _draw_comic_character(
        self,
        p: QPainter,
        *,
        cx: float,
        base_y: float,
        spec: dict[str, Any],
        facing_right: bool,
        is_speaking: bool,
        is_active: bool,
        emotion: str,
        is_dark: bool,
    ) -> None:
        t = self._phase
        bob = math.sin(t * (2.6 if is_speaking else 1.2) + (0.0 if facing_right else 1.5)) * (3.2 if is_speaking else 1.6)
        outline = QColor("#1C1917")
        skin = QColor(spec.get("skin", "#F1C7A3"))
        shirt = QColor(spec.get("shirt", "#B45309"))
        hair = QColor(spec.get("hair", "#292524"))
        style = spec.get("style", "boy")

        # Subtle highlight halo behind active speaker
        if is_active:
            p.setPen(Qt.PenStyle.NoPen)
            halo_r = 52.0 + (math.sin(t * 2.5) * 3.0 if is_speaking else 0.0)
            p.setBrush(QColor(245, 158, 11, 52) if self._is_proverb else QColor(15, 118, 110, 42))
            p.drawEllipse(QPointF(cx, base_y - 68 + bob), halo_r, halo_r)

        # Torso / Shirt
        torso = QRectF(cx - 28, base_y - 64 + bob * 0.5, 56, 48)
        p.setBrush(shirt)
        p.setPen(QPen(outline, 2.0))
        p.drawRoundedRect(torso, 18, 18)

        # Animated gesturing / waving arm
        dir_x = 1.0 if facing_right else -1.0
        arm_wave = math.sin(t * 4.0) * 9.0 if (emotion == "wave" or is_speaking) else 0.0
        shoulder = QPointF(cx + dir_x * 24, base_y - 48 + bob * 0.5)
        hand = QPointF(
            cx + dir_x * (40 if (emotion in ("wave", "cheer") or is_speaking) else 32),
            base_y - (68 + arm_wave if emotion in ("wave", "cheer") else (54 + arm_wave * 0.5)),
        )
        p.setPen(QPen(shirt, 9.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(shoulder, hand)
        p.setPen(QPen(outline, 1.8))
        p.setBrush(skin)
        p.drawEllipse(hand, 6.5, 6.5)

        # Head
        head_y = base_y - 92 + bob
        head_r = 28.0
        if style == "girl" or style == "teacher":
            # Back hair / headscarf drape
            p.setBrush(hair if style == "girl" else shirt.darker(115))
            p.setPen(QPen(outline, 2.0))
            p.drawRoundedRect(QRectF(cx - 31, head_y - 26, 62, 56), 24, 24)

        p.setBrush(skin)
        p.setPen(QPen(outline, 2.2))
        p.drawEllipse(QPointF(cx, head_y), head_r, head_r)

        # Top hair cap
        if style == "boy" or style == "elder":
            p.setBrush(hair)
            p.setPen(QPen(outline, 1.8))
            hair_path = QPainterPath()
            hair_path.moveTo(cx - 27, head_y - 6)
            hair_path.cubicTo(cx - 26, head_y - 36, cx + 26, head_y - 36, cx + 27, head_y - 6)
            hair_path.cubicTo(cx + 12, head_y - 18, cx - 12, head_y - 18, cx - 27, head_y - 6)
            p.drawPath(hair_path)
            if style == "elder":
                # Friendly white beard
                p.setBrush(QColor("#E2E8F0"))
                p.drawChord(QRectF(cx - 20, head_y - 2, 40, 32), 200 * 16, 140 * 16)
        elif style == "girl":
            p.setBrush(hair)
            p.setPen(QPen(outline, 1.6))
            p.drawChord(QRectF(cx - 28, head_y - 29, 56, 30), 0, 180 * 16)

        # Blinking Eyes
        eye_offset = dir_x * 4.0
        blink = (math.sin(t * 0.65 + (0.0 if facing_right else 2.1)) > 0.96)
        for ex in (cx - 9 + eye_offset, cx + 9 + eye_offset):
            if blink:
                p.setPen(QPen(outline, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(QPointF(ex - 4, head_y - 3), QPointF(ex + 4, head_y - 3))
            else:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(outline)
                p.drawEllipse(QPointF(ex, head_y - 3), 3.4, 4.0)
                p.setBrush(QColor("#FFFFFF"))
                p.drawEllipse(QPointF(ex + 1.0, head_y - 4.2), 1.3, 1.3)

        # Stylish glasses for teacher / elder
        if style in ("teacher", "elder"):
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor("#334155"), 1.8))
            p.drawEllipse(QPointF(cx - 9 + eye_offset, head_y - 3), 7.2, 6.2)
            p.drawEllipse(QPointF(cx + 9 + eye_offset, head_y - 3), 7.2, 6.2)
            p.drawLine(QPointF(cx - 2 + eye_offset, head_y - 3), QPointF(cx + 2 + eye_offset, head_y - 3))

        # Rosy cheeks
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(239, 68, 68, 55))
        p.drawEllipse(QPointF(cx - 15 + eye_offset, head_y + 5), 4.5, 2.6)
        p.drawEllipse(QPointF(cx + 15 + eye_offset, head_y + 5), 4.5, 2.6)

        # Mouth — animated lip-sync when speaking!
        mx = cx + eye_offset
        my = head_y + 11
        if is_speaking:
            open_h = 3.0 + 5.5 * abs(math.sin(t * 6.5))
            p.setPen(QPen(outline, 1.8))
            p.setBrush(QColor("#991B1B"))
            p.drawEllipse(QPointF(mx, my), 6.5, open_h)
        else:
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(outline, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawArc(QRectF(mx - 8, my - 6, 16, 10), 205 * 16, 130 * 16)

        # Sparkle / wisdom star above character when sharing a famous proverb
        if self._is_proverb and is_active:
            sy = head_y - 40 + math.sin(t * 3.0) * 3.0
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#F59E0B"))
            p.drawEllipse(QPointF(cx, sy), 6.0, 6.0)

        # Character name plate
        nf = QFont("Noto Sans", 9)
        nf.setBold(True)
        p.setFont(nf)
        name_txt = spec["ar"] if self.lang == "ar" else spec["de"]
        nrect = QRectF(cx - 52, base_y - 12, 104, 18)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(15, 23, 42, 195) if is_dark else QColor(255, 253, 249, 225))
        p.drawRoundedRect(nrect, 9, 9)
        p.setPen(QColor("#FDE68A") if is_dark else QColor("#1C1917"))
        p.drawText(nrect, Qt.AlignmentFlag.AlignCenter, name_txt)

    def _draw_scene_backdrop(self, p: QPainter, w: float, h: float) -> None:
        t = self._phase
        scene = self.scene_id
        p.setPen(Qt.PenStyle.NoPen)

        if scene == "morning_sun":
            sun_x = w * 0.24
            sun_y = 54.0 + math.sin(t * 0.7) * 4.0
            p.setBrush(QColor(245, 158, 11, 42))
            p.drawEllipse(QPointF(sun_x, sun_y), 36, 36)
            p.setBrush(QColor("#F59E0B"))
            p.drawEllipse(QPointF(sun_x, sun_y), 18, 18)
            self._draw_cloud(p, w * 0.72 + math.sin(t * 0.45) * 20, 42.0, 0.85, QColor(255, 253, 249, 195))
            p.setBrush(QColor("#E3BC91"))
            p.drawEllipse(QPointF(w * 0.3, h + 18), 260, 74)
            p.setBrush(QColor("#D39E6A"))
            p.drawEllipse(QPointF(w * 0.72, h + 24), 250, 68)

        elif scene == "cozy_home":
            p.setBrush(QColor("#CBDCC8"))
            p.drawEllipse(QPointF(w * 0.5, h + 22), w * 0.55, 72)
            # Soft glowing windows silhouettes in background
            for gx in (w * 0.22, w * 0.78):
                p.setBrush(QColor(245, 158, 11, 130 + int(30 * math.sin(t * 1.4))))
                p.drawRoundedRect(QRectF(gx - 14, 48, 28, 34), 6, 6)

        elif scene == "study_desk":
            letters = ["أ", "ب", "ق", "م", "ع", "ن"]
            lf = QFont("Amiri", 18)
            lf.setBold(True)
            p.setFont(lf)
            for idx, ch in enumerate(letters):
                prog = ((t * 0.22) + idx * 0.17) % 1.0
                lx = w * 0.18 + idx * (w * 0.13) + math.sin(t + idx) * 8
                ly = h - 42 - prog * (h - 70)
                alpha = int(130 * math.sin(prog * math.pi))
                p.setPen(QColor(15, 118, 110, alpha))
                p.drawText(QPointF(lx, ly), ch)

        elif scene == "cafe_market":
            stripe_w = 34.0
            count = int(w / stripe_w) + 1
            for i in range(count):
                p.setBrush(QColor(180, 83, 9, 135) if i % 2 == 0 else QColor(255, 253, 249, 170))
                p.drawRoundedRect(QRectF(i * stripe_w, -10, stripe_w, 30), 6, 6)

        elif scene == "nature_weather":
            self._draw_cloud(p, w * 0.26 + math.sin(t * 0.4) * 16, 40.0, 0.9, QColor(255, 253, 249, 210))
            self._draw_cloud(p, w * 0.74 + math.cos(t * 0.4) * 18, 46.0, 0.75, QColor(255, 253, 249, 195))
            p.setPen(QPen(QColor(29, 78, 216, 130), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for i in range(12):
                rx = w * 0.14 + i * (w * 0.065)
                ry = 52.0 + ((t * 48.0 + i * 21.0) % (h - 75))
                p.drawLine(QPointF(rx, ry), QPointF(rx - 3.0, ry + 10.0))

        elif scene == "animals_fable":
            p.setBrush(QColor("#E6BA7E"))
            p.drawEllipse(QPointF(w * 0.28, h + 24), 280, 74)
            p.setBrush(QColor("#D49B54"))
            p.drawEllipse(QPointF(w * 0.75, h + 28), 260, 70)
            p.setPen(QPen(QColor("#78350F"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for i in range(3):
                bx = 120.0 + ((t * 32.0 + i * 160.0) % max(200.0, w - 240.0))
                by = 42.0 + i * 14.0 + math.sin(t * 2.2 + i) * 5.0
                wing = math.sin(t * 4.5 + i) * 4.5
                p.drawLine(QPointF(bx - 8, by + wing), QPointF(bx, by))
                p.drawLine(QPointF(bx, by), QPointF(bx + 8, by + wing))

        elif scene == "city_travel":
            for bx, bh, bw in [(140, 80, 38), (200, 105, 44), (w - 260, 96, 42), (w - 190, 76, 36)]:
                p.setBrush(QColor(147, 180, 232, 130))
                p.drawRoundedRect(QRectF(bx, h - 28 - bh, bw, bh), 6, 6)
            tx = -110.0 + ((t * 68.0) % (w + 220.0))
            p.setBrush(QColor(29, 78, 216, 155))
            p.drawRoundedRect(QRectF(tx, h - 46, 108, 20), 8, 8)

        elif scene == "modern_tech":
            p.setPen(QPen(QColor(29, 78, 216, 65), 2.0))
            for i in range(4):
                rad = 26.0 + i * 24.0 + math.sin(t * 1.5 - i * 0.5) * 4.0
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawEllipse(QPointF(w * 0.5, h * 0.5), rad * 2.2, rad)

        elif scene == "sport_health":
            p.setPen(QPen(QColor(15, 118, 110, 85), 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.setBrush(Qt.BrushStyle.NoBrush)
            wave = QPainterPath(QPointF(0, h - 50))
            for i in range(1, 60):
                wx = (w / 59.0) * i
                wy = (h - 50) + math.sin(t * 2.4 + i * 0.45) * 12.0
                wave.lineTo(wx, wy)
            p.drawPath(wave)

        elif scene == "culture_night":
            stars = [(w * 0.18, 34), (w * 0.28, 60), (w * 0.42, 26), (w * 0.62, 30), (w * 0.76, 56), (w * 0.84, 34)]
            for idx, (sx, sy) in enumerate(stars):
                tw = 0.45 + 0.55 * abs(math.sin(t * 1.6 + idx * 1.1))
                p.setBrush(QColor(253, 230, 138, int(255 * tw)))
                r = 2.0 + 2.2 * tw
                p.drawEllipse(QPointF(sx, sy), r, r)
            # Crescent moon
            mx, my = w * 0.20, 48.0
            p.setBrush(QColor("#FBBF24"))
            p.drawEllipse(QPointF(mx, my), 18, 18)
            p.setBrush(QColor("#172235"))
            p.drawEllipse(QPointF(mx + 7, my - 3), 15, 15)

    def _draw_cloud(self, p: QPainter, x: float, y: float, scale: float, color: QColor) -> None:
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color)
        p.drawEllipse(QPointF(x, y), 24 * scale, 14 * scale)
        p.drawEllipse(QPointF(x - 18 * scale, y + 4 * scale), 16 * scale, 11 * scale)
        p.drawEllipse(QPointF(x + 20 * scale, y + 4 * scale), 17 * scale, 11 * scale)
