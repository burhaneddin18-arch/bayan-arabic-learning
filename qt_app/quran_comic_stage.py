"""
4-Panel Respectful Islamic Comic Stage for Bayan v11.0.0 — Quranic Stories (قِصَصُ القُرْآنِ).

Draws 4 synchronized, animated comic panels side-by-side matching each story's 4 scenes.
Follows authentic Islamic visual etiquette (Adab): NEVER depicts faces of prophets;
illustrates rich atmospheric landscapes, symbolic motifs (Ark on waves, Kaaba, parted sea,
cool blooming fire-garden, glowing scroll & pen, hoopoe & ant, whale in deep ocean,
cave with sunbeams, palm & stream, starry sky, scales, birds, mountains) with comic frames
and narration banners. Clicking any panel jumps straight to that scene & plays its audio.
"""

from __future__ import annotations

import math
from typing import Any

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QMouseEvent, QPainter, QPainterPath, QPen, QPolygonF, QRadialGradient
from PySide6.QtWidgets import QWidget


class QuranComicStageWidget(QWidget):
    """Animated 4-panel illustrated comic strip for Quranic stories with clickable panels."""

    panel_clicked = Signal(int)  # scene index (0..3)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumHeight(218)
        self.setMaximumHeight(240)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._story: dict[str, Any] | None = None
        self._active_panel: int = 0
        self._dark: bool = False
        self._lang: str = "de"
        self._phase: float = 0.0
        self._panel_rects: list[QRectF] = []

        self._timer = QTimer(self)
        self._timer.setInterval(60)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_dark_mode(self, dark: bool) -> None:
        self._dark = dark
        self.update()

    def set_language(self, lang: str) -> None:
        self._lang = lang
        self.update()

    def set_story(self, story: dict[str, Any], active_panel: int = 0) -> None:
        self._story = story
        self._active_panel = max(0, min(active_panel, len(story.get("scenes", [])) - 1))
        self.update()

    def set_active_panel(self, idx: int) -> None:
        self._active_panel = idx
        self.update()

    def set_playing(self, playing: bool) -> None:
        if playing and not self._timer.isActive():
            self._timer.start()
        elif not playing and self._timer.isActive():
            self._timer.stop()

    def _tick(self) -> None:
        self._phase = (self._phase + 0.08) % (math.tau * 10.0)
        if self.isVisible():
            self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        pos = event.position()
        for idx, rect in enumerate(self._panel_rects):
            if rect.contains(pos):
                self._active_panel = idx
                self.update()
                self.panel_clicked.emit(idx)
                return
        super().mousePressEvent(event)

    # ------------------------------------------------------------------ Painting
    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        w, h = float(self.width()), float(self.height())
        outer = QRectF(1, 1, w - 2, h - 2)

        # Comic strip outer container
        bg_c = QColor("#111827") if self._dark else QColor("#FFFDF9")
        border_c = QColor("#334155") if self._dark else QColor("#E2DDD5")
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(bg_c)
        p.drawRoundedRect(outer, 16, 16)

        scenes = (self._story or {}).get("scenes", [])
        if not scenes:
            p.end()
            return

        pal = (self._story or {}).get("palette", ["#0EA5E9", "#BAE6FD", "#0D9488"])
        c_sky1 = QColor(pal[0])
        c_sky2 = QColor(pal[1])
        c_acc = QColor(pal[2])

        n = min(4, len(scenes))
        pad = 10.0
        gap = 10.0
        pw = (w - 2 * pad - (n - 1) * gap) / n
        ph = h - 2 * pad
        self._panel_rects = []

        for idx in range(n):
            sc = scenes[idx]
            x = pad + idx * (pw + gap)
            y = pad
            rect = QRectF(x, y, pw, ph)
            self._panel_rects.append(rect)
            is_act = (idx == self._active_panel)
            self._draw_panel(p, rect, sc, idx, is_act, c_sky1, c_sky2, c_acc)

        # Outer crisp border (NoBrush!)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(border_c, 1.4))
        p.drawRoundedRect(outer, 16, 16)
        p.end()

    def _draw_panel(
        self,
        p: QPainter,
        rect: QRectF,
        scene: dict[str, Any],
        idx: int,
        is_active: bool,
        c_sky1: QColor,
        c_sky2: QColor,
        c_acc: QColor,
    ) -> None:
        p.save()
        clip = QPainterPath()
        clip.addRoundedRect(rect, 12, 12)
        p.setClipPath(clip)

        # Sky gradient
        motif = scene.get("panel_motif", "sunrise_hope")
        sky_grad = QLinearGradient(rect.left(), rect.top(), rect.left(), rect.bottom())
        if motif in ("stars_sky", "whale_sea", "cave_sun"):
            sky_grad.setColorAt(0.0, QColor("#0F172A"))
            sky_grad.setColorAt(0.65, QColor("#1E3A8A"))
            sky_grad.setColorAt(1.0, QColor("#0E7490"))
        elif motif in ("storm_clouds", "wind_storm"):
            sky_grad.setColorAt(0.0, QColor("#334155"))
            sky_grad.setColorAt(0.6, QColor("#64748B"))
            sky_grad.setColorAt(1.0, QColor("#CBD5E1"))
        elif motif in ("fire_garden",):
            sky_grad.setColorAt(0.0, QColor("#7C2D12"))
            sky_grad.setColorAt(0.55, QColor("#EA580C"))
            sky_grad.setColorAt(1.0, QColor("#FDE68A"))
        else:
            sky_grad.setColorAt(0.0, c_sky1)
            sky_grad.setColorAt(0.7, c_sky2)
            sky_grad.setColorAt(1.0, QColor("#FEF3C7"))

        p.fillRect(rect, sky_grad)

        # Subtle comic halftone sky glow
        cx = rect.center().x()
        cy = rect.top() + rect.height() * 0.46
        glow = QRadialGradient(cx, cy - 10, rect.width() * 0.55)
        glow.setColorAt(0.0, QColor(255, 255, 255, 70 if is_active else 36))
        glow.setColorAt(1.0, QColor(255, 255, 255, 0))
        p.fillRect(rect, glow)

        # Draw scene-specific comic illustration!
        self._draw_motif(p, rect, motif, c_acc, idx)

        # Top-left comic scene pill
        pill_txt = f"Szene {idx + 1}" if self._lang == "de" else f"المَشْهَد {idx + 1}"
        pill_r = QRectF(rect.left() + 8, rect.top() + 7, 68, 20)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#F59E0B") if is_active else QColor(15, 23, 42, 165))
        p.drawRoundedRect(pill_r, 10, 10)
        p.setPen(QColor("#0F172A") if is_active else QColor("#FFFFFF"))
        p.setFont(QFont("DejaVu Sans", 8, QFont.Weight.Bold))
        p.drawText(pill_r, Qt.AlignmentFlag.AlignCenter, pill_txt)

        # Active sound badge top-right
        if is_active:
            spk_r = QRectF(rect.right() - 32, rect.top() + 7, 24, 20)
            p.setBrush(QColor(15, 23, 42, 185))
            p.drawRoundedRect(spk_r, 10, 10)
            p.setPen(QColor("#FDE68A"))
            p.drawText(spk_r, Qt.AlignmentFlag.AlignCenter, "🔊")

        # Bottom comic caption banner
        cap_h = 34.0
        cap_rect = QRectF(rect.left(), rect.bottom() - cap_h, rect.width(), cap_h)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(15, 23, 42, 212) if (self._dark or is_active) else QColor(255, 255, 255, 232))
        p.drawRect(cap_rect)

        caption = scene.get("panel_caption_de", f"Szene {idx + 1}")
        if "·" in caption:
            caption = caption.split("·", 1)[1].strip()
        if len(caption) > 30:
            caption = caption[:29].rstrip() + "…"
        p.setPen(QColor("#F8FAFC") if (self._dark or is_active) else QColor("#0F172A"))
        p.setFont(QFont("DejaVu Sans", 8, QFont.Weight.Bold))
        p.drawText(cap_rect.adjusted(6, 0, -6, 0), Qt.AlignmentFlag.AlignCenter, caption)

        p.restore()

        # Crisp comic panel border (active glows gold!)
        p.setBrush(Qt.BrushStyle.NoBrush)
        if is_active:
            p.setPen(QPen(QColor("#F59E0B"), 3.0))
        else:
            p.setPen(QPen(QColor("#334155") if self._dark else QColor("#CBD5E1"), 1.5))
        p.drawRoundedRect(rect, 12, 12)

    def _draw_motif(self, p: QPainter, r: QRectF, motif: str, acc: QColor, idx: int) -> None:
        w, h = r.width(), r.height()
        cx = r.center().x()
        base_y = r.bottom() - 34.0
        bob = math.sin(self._phase + idx * 1.1) * 3.0

        # Ground strip helper
        def draw_ground(color_hex: str, height_frac: float = 0.24) -> float:
            gy = base_y - h * height_frac
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(color_hex))
            p.drawRect(QRectF(r.left(), gy, w, base_y - gy))
            return gy

        if motif in ("ark_waves", "ark_build"):
            # Deep animated ocean waves + wooden Ark
            water_y = base_y - h * 0.30
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#0284C7"))
            p.drawRect(QRectF(r.left(), water_y, w, base_y - water_y))
            # Wooden Ark hull
            ark_y = water_y - 12 + (bob if motif == "ark_waves" else 0)
            hull = QPolygonF([
                QPointF(cx - 56, ark_y),
                QPointF(cx + 56, ark_y),
                QPointF(cx + 42, ark_y + 24),
                QPointF(cx - 42, ark_y + 24),
            ])
            p.setBrush(QColor("#92400E"))
            p.setPen(QPen(QColor("#451A03"), 1.8))
            p.drawPolygon(hull)
            # Cabin on ark
            p.setBrush(QColor("#B45309"))
            p.drawRoundedRect(QRectF(cx - 32, ark_y - 20, 64, 21), 4, 4)
            # Small warm cabin windows
            p.setBrush(QColor("#FDE68A"))
            p.setPen(Qt.PenStyle.NoPen)
            for wx in (-20, -4, 12):
                p.drawRoundedRect(QRectF(cx + wx, ark_y - 14, 9, 9), 2, 2)
            # Animated waves over hull base
            p.setBrush(QColor("#0369A1"))
            for i in range(6):
                wx = r.left() + i * (w / 5.0) + math.sin(self._phase + i) * 4
                p.drawEllipse(QPointF(wx, water_y + 14), 26, 10)

        elif motif == "kaaba":
            gy = draw_ground("#E7E5E4", 0.22)
            # Golden light rays behind Kaaba
            p.setPen(QPen(QColor(253, 224, 71, 130), 2.0))
            for ang in range(-75, 80, 15):
                rad = math.radians(ang - 90)
                p.drawLine(QPointF(cx, gy - 32), QPointF(cx + 85 * math.cos(rad), gy - 32 + 85 * math.sin(rad)))
            # Kaaba cube
            kb = QRectF(cx - 32, gy - 66, 64, 66)
            p.setPen(QPen(QColor("#0F172A"), 2.0))
            p.setBrush(QColor("#1E293B"))
            p.drawRect(kb)
            # Golden Kiswa band (Hizam)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#F59E0B"))
            p.drawRect(QRectF(kb.left() + 1, kb.top() + 16, kb.width() - 2, 8))
            # Golden door
            p.setBrush(QColor("#D97706"))
            p.drawRoundedRect(QRectF(cx + 8, kb.top() + 30, 14, 24), 2, 2)

        elif motif == "sea_parting":
            # Two towering walls of blue water + dry golden path in middle!
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#FDE68A"))
            path_poly = QPolygonF([
                QPointF(cx - 12, r.top() + 45),
                QPointF(cx + 12, r.top() + 45),
                QPointF(cx + 42, base_y),
                QPointF(cx - 42, base_y),
            ])
            p.drawPolygon(path_poly)
            # Left & right curling water walls
            p.setBrush(QColor("#0284C7"))
            p.drawRoundedRect(QRectF(r.left() - 6, r.top() + 50 + bob * 0.5, cx - r.left() - 22, base_y - r.top() - 46), 18, 18)
            p.drawRoundedRect(QRectF(cx + 28, r.top() + 50 - bob * 0.5, r.right() - cx - 22, base_y - r.top() - 46), 18, 18)
            # White sea foam crests
            p.setBrush(QColor("#E0F2FE"))
            for side in (-1, 1):
                for fy in range(60, int(base_y - r.top() - 10), 22):
                    p.drawEllipse(QPointF(cx + side * (26 + (fy - 60) * 0.12), r.top() + fy + bob * 0.4), 7, 5)

        elif motif == "whale_sea":
            # Deep ocean + gentle giant whale + glowing prayer star above
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#0369A1"))
            p.drawEllipse(QPointF(cx, base_y - 36 + bob), 58, 28)
            # Tail fluke
            tail = QPolygonF([
                QPointF(cx + 48, base_y - 36 + bob),
                QPointF(cx + 72, base_y - 54 + bob),
                QPointF(cx + 68, base_y - 24 + bob),
            ])
            p.drawPolygon(tail)
            # Belly curve
            p.setBrush(QColor("#7DD3FC"))
            p.drawChord(QRectF(cx - 48, base_y - 52 + bob, 90, 42), 195 * 16, 145 * 16)
            # Prayer light beam descending from heaven
            p.setBrush(QColor(253, 224, 71, 65))
            beam = QPolygonF([
                QPointF(cx - 8, r.top() + 18),
                QPointF(cx + 8, r.top() + 18),
                QPointF(cx + 38, base_y - 36),
                QPointF(cx - 38, base_y - 36),
            ])
            p.drawPolygon(beam)

        elif motif == "fire_garden":
            # Flames around outer edges, cool emerald blooming flowers in the center!
            p.setPen(Qt.PenStyle.NoPen)
            for fx in (r.left() + 26, r.left() + 50, r.right() - 50, r.right() - 26):
                p.setBrush(QColor("#F97316"))
                p.drawEllipse(QPointF(fx, base_y - 26 + bob), 16, 30)
                p.setBrush(QColor("#FDE047"))
                p.drawEllipse(QPointF(fx, base_y - 18 + bob * 0.5), 9, 18)
            # Cool peaceful green sanctuary circle in center
            p.setBrush(QColor("#10B981"))
            p.drawEllipse(QPointF(cx, base_y - 28), 34, 34)
            p.setBrush(QColor("#ECFDF5"))
            p.drawEllipse(QPointF(cx, base_y - 28), 22, 22)
            # Blooming flower dots
            for fx, fy, col in ((-9, -4, "#F43F5E"), (9, -6, "#6366F1"), (0, 6, "#F59E0B")):
                p.setBrush(QColor(col))
                p.drawEllipse(QPointF(cx + fx, base_y - 28 + fy), 5, 5)

        elif motif == "stars_sky":
            # Golden crescent moon + twinkling stars (for Yusuf / Ibrahim / Idris)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#FDE047"))
            p.drawEllipse(QPointF(cx - 34, r.top() + 54), 18, 18)
            p.setBrush(QColor("#0F172A"))
            p.drawEllipse(QPointF(cx - 27, r.top() + 50), 16, 16)
            # 11 twinkling stars
            p.setBrush(QColor("#FEF08A"))
            for i in range(11):
                sx = r.left() + 22 + ((i * 39) % int(max(40, w - 44)))
                sy = r.top() + 34 + ((i * 27) % int(max(30, h - 96)))
                sr = 2.4 + 1.4 * abs(math.sin(self._phase + i))
                p.drawEllipse(QPointF(sx, sy), sr, sr)
            draw_ground("#1E293B", 0.16)

        elif motif == "cave_sun":
            # Mountain silhouette with warm arched cave opening + sunbeams passing softly
            p.setPen(Qt.PenStyle.NoPen)
            mtn = QPolygonF([
                QPointF(r.left() - 6, base_y),
                QPointF(cx - 22, r.top() + 30),
                QPointF(cx + 38, r.top() + 38),
                QPointF(r.right() + 6, base_y),
            ])
            p.setBrush(QColor("#475569"))
            p.drawPolygon(mtn)
            # Cave arch
            p.setBrush(QColor("#0F172A"))
            p.drawChord(QRectF(cx - 34, base_y - 54, 68, 108), 0, 180 * 16)
            # Warm sun & oblique golden ray passing gently across mouth
            p.setBrush(QColor("#FBBF24"))
            p.drawEllipse(QPointF(r.right() - 32, r.top() + 40), 14, 14)
            p.setBrush(QColor(253, 224, 71, 65))
            ray = QPolygonF([
                QPointF(r.right() - 36, r.top() + 46),
                QPointF(r.right() - 22, r.top() + 50),
                QPointF(cx + 22, base_y),
                QPointF(cx - 8, base_y),
            ])
            p.drawPolygon(ray)

        elif motif == "hoopoe_ant":
            gy = draw_ground("#BBF7D0", 0.24)
            # Stylized hoopoe bird with crown crest flying gracefully
            bx, by = cx - 8, r.top() + 64 + bob
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#D97706"))
            p.drawEllipse(QPointF(bx, by), 22, 11)
            # Striped wings
            p.setBrush(QColor("#1E293B"))
            wing = QPolygonF([QPointF(bx - 6, by - 4), QPointF(bx + 18, by - 24 - bob * 0.6), QPointF(bx + 14, by + 2)])
            p.drawPolygon(wing)
            # Crown crest
            p.setPen(QPen(QColor("#B45309"), 2.0))
            for cr in (-4, 0, 4):
                p.drawLine(QPointF(bx - 16, by - 6), QPointF(bx - 18 + cr * 2, by - 16))
            # Tiny ant on green hill below
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#451A03"))
            for ax in (-6, 0, 6):
                p.drawEllipse(QPointF(cx + 28 + ax, gy + 10), 3.2, 2.5)

        elif motif in ("palm_stream", "oasis_spring"):
            gy = draw_ground("#FEF3C7" if motif == "palm_stream" else "#FDE68A", 0.25)
            # Sparkling blue stream
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#0EA5E9"))
            p.drawRoundedRect(QRectF(r.left() + 14, gy + 8, w - 28, 14), 7, 7)
            # Date palm trunk & fronds
            p.setPen(QPen(QColor("#78350F"), 7.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(cx - 10, gy + 6), QPointF(cx + 2, gy - 54))
            p.setPen(QPen(QColor("#15803D"), 4.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for ang in (-150, -120, -60, -30, 10, 170):
                rad = math.radians(ang)
                p.drawLine(QPointF(cx + 2, gy - 54), QPointF(cx + 2 + 34 * math.cos(rad), gy - 54 + 22 * math.sin(rad)))
            # Golden dates
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#B45309"))
            for dx, dy in ((-6, 6), (6, 7), (0, 10)):
                p.drawEllipse(QPointF(cx + 2 + dx, gy - 54 + dy), 3.5, 4.5)

        elif motif == "scales_market":
            gy = draw_ground("#FEF3C7", 0.20)
            # Balanced golden scales of justice!
            p.setPen(QPen(QColor("#B45309"), 3.2))
            p.drawLine(QPointF(cx, gy), QPointF(cx, gy - 68))
            p.drawLine(QPointF(cx - 24, gy), QPointF(cx + 24, gy))
            p.drawLine(QPointF(cx - 42, gy - 60), QPointF(cx + 42, gy - 60))
            p.setPen(QPen(QColor("#D97706"), 1.6))
            for side in (-1, 1):
                px = cx + side * 40
                p.drawLine(QPointF(px, gy - 60), QPointF(px - 12, gy - 32))
                p.drawLine(QPointF(px, gy - 60), QPointF(px + 12, gy - 32))
                p.setBrush(QColor("#F59E0B"))
                p.drawChord(QRectF(px - 16, gy - 42, 32, 20), 180 * 16, 180 * 16)

        elif motif == "scroll_pen":
            # Parchment scroll + glowing calligraphy reed pen (Qalam)
            p.setPen(QPen(QColor("#B45309"), 1.8))
            p.setBrush(QColor("#FFFBEB"))
            sc_rect = QRectF(cx - 46, r.top() + 44, 92, 72)
            p.drawRoundedRect(sc_rect, 8, 8)
            p.setPen(QPen(QColor("#94A3B8"), 2.0))
            for ly in (60, 74, 88, 100):
                p.drawLine(QPointF(cx - 30, r.top() + ly), QPointF(cx + 30, r.top() + ly))
            # Reed pen
            p.setPen(QPen(QColor("#4F46E5"), 4.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(cx + 12, r.top() + 86 + bob * 0.4), QPointF(cx + 46, r.top() + 36 + bob * 0.4))

        elif motif == "mountain_wall":
            gy = draw_ground("#CBD5E1", 0.18)
            p.setPen(Qt.PenStyle.NoPen)
            # Two steep mountains + strong iron/copper wall between them
            p.setBrush(QColor("#475569"))
            p.drawPolygon(QPolygonF([QPointF(r.left(), gy), QPointF(r.left() + 34, r.top() + 34), QPointF(cx - 18, gy)]))
            p.drawPolygon(QPolygonF([QPointF(cx + 18, gy), QPointF(r.right() - 34, r.top() + 34), QPointF(r.right(), gy)]))
            # Iron-copper barrier wall
            p.setBrush(QColor("#B45309"))
            p.setPen(QPen(QColor("#451A03"), 1.6))
            p.drawRect(QRectF(cx - 24, r.top() + 56, 48, gy - (r.top() + 56)))
            p.setPen(QPen(QColor("#FDE68A"), 1.4))
            for wy in range(int(r.top() + 68), int(gy), 14):
                p.drawLine(QPointF(cx - 23, wy), QPointF(cx + 23, wy))

        elif motif == "elephant_birds":
            gy = draw_ground("#FED7AA", 0.22)
            # Stylized elephant silhouette + birds in the sky above
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#475569"))
            p.drawRoundedRect(QRectF(cx - 34, gy - 42, 54, 34), 14, 14)
            p.drawEllipse(QPointF(cx - 34, gy - 32), 16, 15)
            p.drawRect(QRectF(cx - 28, gy - 12, 10, 14))
            p.drawRect(QRectF(cx + 4, gy - 12, 10, 14))
            # Flocks of birds flying above
            p.setPen(QPen(QColor("#0F172A"), 2.0))
            for i in range(6):
                bx = r.left() + 26 + i * 28
                by = r.top() + 40 + (i % 2) * 14 + bob * 0.6
                p.drawLine(QPointF(bx - 7, by), QPointF(bx, by - 5))
                p.drawLine(QPointF(bx, by - 5), QPointF(bx + 7, by))

        elif motif in ("well_palace", "desert_pillars", "camel_rock"):
            gy = draw_ground("#FDE68A", 0.24)
            p.setPen(QPen(QColor("#92400E"), 1.6))
            p.setBrush(QColor("#D97706"))
            # Arched sandstone architecture / pillars
            for px in (cx - 42, cx - 10, cx + 22):
                p.drawRoundedRect(QRectF(px, gy - 54, 20, 54), 3, 3)
            p.setBrush(QColor("#F59E0B"))
            p.drawChord(QRectF(cx - 26, gy - 78, 52, 48), 0, 180 * 16)

        else:
            # Serene garden, olive branch, hills, raven, sunrise_hope, earth_light, rainbow_peak, crown_harp
            gy = draw_ground("#86EFAC" if motif in ("garden_tree", "olive_peace") else "#FDE68A", 0.24)
            # Warm sun + soft hills
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#FBBF24"))
            p.drawEllipse(QPointF(cx, gy - 44 + bob * 0.3), 20, 20)
            p.setBrush(QColor("#0D9488"))
            p.drawChord(QRectF(r.left() - 20, gy - 26, w * 0.72, 60), 0, 180 * 16)
            p.setBrush(QColor("#059669"))
            p.drawChord(QRectF(cx - 10, gy - 20, w * 0.65, 50), 0, 180 * 16)
            if motif in ("garden_tree", "olive_peace"):
                p.setBrush(QColor("#78350F"))
                p.drawRect(QRectF(cx - 4, gy - 32, 8, 34))
                p.setBrush(QColor("#15803D"))
                p.drawEllipse(QPointF(cx, gy - 46), 24, 20)
            elif motif == "raven_earth":
                p.setBrush(QColor("#1E293B"))
                p.drawEllipse(QPointF(cx + 16, gy - 8), 14, 9)
                p.drawEllipse(QPointF(cx + 6, gy - 14), 7, 7)
            elif motif == "crown_harp":
                crown = QPolygonF([
                    QPointF(cx - 22, gy - 12),
                    QPointF(cx - 26, gy - 34),
                    QPointF(cx - 10, gy - 22),
                    QPointF(cx, gy - 38),
                    QPointF(cx + 10, gy - 22),
                    QPointF(cx + 26, gy - 34),
                    QPointF(cx + 22, gy - 12),
                ])
                p.setBrush(QColor("#F59E0B"))
                p.setPen(QPen(QColor("#92400E"), 1.6))
                p.drawPolygon(crown)
