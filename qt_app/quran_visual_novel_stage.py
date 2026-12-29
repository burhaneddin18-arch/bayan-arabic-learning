"""
Cinematic Visual-Novel Storybook Stage for Bayan v12.0.0 — All 30 Full Quranic Stories.

Inspired by classic illustrated visual-novel storytelling:
- Full-bleed richly lit animated backdrop (16 distinct handcrafted vector worlds with
  volumetric golden sunbeams, drifting dust motes, fireflies, twinkling stars, rain/waves,
  bubbles, soaring birds, glowing embers & smooth scene cross-fades)
- Friendly animated Scholar-Storyteller guide (Hakawātī) standing on the left with gentle
  breathing, blinking, hand-gesturing & speaking animation (strictly respectful Islamic Adab:
  narrator guide only — NEVER depicts prophets!)
- Translucent dark velvet bottom storytelling veil with glowing moon-wreath emblem &
  delicate golden ornamental filigree flourish!
"""

from __future__ import annotations

import math
import random
from typing import Any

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
    QRadialGradient,
)
from PySide6.QtWidgets import QWidget


class QuranVisualNovelCanvas(QWidget):
    """Full-bleed animated visual-novel cinema canvas behind the interactive narration overlay."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._backdrop: str = "garden_palace"
        self._ambient_fx: str = "sunbeams"
        self._scene_idx: int = 0
        self._scene_total: int = 8
        self._speaking: bool = False
        self._show_narrator: bool = True
        self.show_veil: bool = True  # dark bar for text at the bottom
        self._phase: float = 0.0
        self._fade_in: float = 1.0  # 0.0 -> 1.0 smooth scene fade

        # Deterministic particle seeds for smooth atmospheric motion
        rng = random.Random(42)
        self._particles: list[tuple[float, float, float, float, float]] = [
            (rng.random(), rng.random(), 0.25 + rng.random() * 0.75, rng.random() * math.tau, 2.0 + rng.random() * 3.5)
            for _ in range(34)
        ]

        self._timer = QTimer(self)
        self._timer.setInterval(45)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_scene(self, backdrop: str, ambient_fx: str, scene_idx: int, scene_total: int) -> None:
        changed = (backdrop != self._backdrop) or (scene_idx != self._scene_idx)
        self._backdrop = backdrop or "garden_palace"
        self._ambient_fx = ambient_fx or "sunbeams"
        self._scene_idx = scene_idx
        self._scene_total = max(1, scene_total)
        if changed:
            self._fade_in = 0.25
        self.update()

    def set_speaking(self, speaking: bool) -> None:
        self._speaking = speaking
        self.update()

    def set_show_narrator(self, show: bool) -> None:
        self._show_narrator = show
        self.update()

    def set_animating(self, running: bool) -> None:
        if running and not self._timer.isActive():
            self._timer.start()
        elif not running and self._timer.isActive():
            self._timer.stop()

    def _tick(self) -> None:
        self._phase = (self._phase + 0.065) % (math.tau * 20.0)
        if self._fade_in < 1.0:
            self._fade_in = min(1.0, self._fade_in + 0.08)
        if self.isVisible():
            self.update()

    # ------------------------------------------------------------------ Master Paint
    def paintEvent(self, _event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        w, h = float(self.width()), float(self.height())
        if w < 10 or h < 10:
            p.end()
            return

        # Clip whole cinema stage to sleek rounded frame
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(0, 0, w, h), 18, 18)
        p.setClipPath(clip)

        # 1. Painted Layered Cinematic World Backdrop
        self._draw_world_backdrop(p, w, h)

        # 2. Volumetric Diagonal Sunbeams / Atmospheric Lighting
        self._draw_volumetric_beams(p, w, h)

        # 3. Animated Ambient Particles (Dust motes, fireflies, stars, rain, embers, bubbles, birds)
        self._draw_particles(p, w, h)

        # 4. Friendly Animated Scholar-Storyteller Guide (Hakawātī) on the left (like Visual Novel character!)
        if self._show_narrator:
            self._draw_narrator_guide(p, w, h)

        # 5. Cinematic Velvet Bottom Dialogue Veil + Moon-Wreath Emblem + Golden Filigree
        if self.show_veil:
            self._draw_cinema_dialogue_veil(p, w, h)

        # 6. Smooth scene fade-in shimmer
        if self._fade_in < 0.99:
            alpha = int((1.0 - self._fade_in) * 145)
            p.fillRect(QRectF(0, 0, w, h), QColor(10, 12, 20, alpha))

        # Crisp outer cinema frame border
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(217, 179, 108, 120), 1.6))
        p.drawRoundedRect(QRectF(1, 1, w - 2, h - 2), 18, 18)
        p.end()

    # ------------------------------------------------------------------ 1. Layered Worlds
    def _draw_world_backdrop(self, p: QPainter, w: float, h: float) -> None:
        bd = self._backdrop
        horizon = h * 0.64
        sway = math.sin(self._phase * 0.5) * 6.0

        # Base sky / room gradient
        sky = QLinearGradient(0, 0, 0, h)
        if bd == "garden_palace":
            # Warm sunlit antique study/chamber (exact warm palette homage to reference image!)
            sky.setColorAt(0.0, QColor("#2C1F16"))
            sky.setColorAt(0.45, QColor("#4A3323"))
            sky.setColorAt(1.0, QColor("#1D140E"))
        elif bd in ("sunlit_cave", "deep_ocean"):
            sky.setColorAt(0.0, QColor("#0B132B"))
            sky.setColorAt(0.55, QColor("#1C2541"))
            sky.setColorAt(1.0, QColor("#0E2A47"))
        elif bd in ("ark_storm", "storm"):
            sky.setColorAt(0.0, QColor("#0F172A"))
            sky.setColorAt(0.5, QColor("#1E293B"))
            sky.setColorAt(1.0, QColor("#0C4A6E"))
        elif bd == "fire_sanctuary":
            sky.setColorAt(0.0, QColor("#431407"))
            sky.setColorAt(0.5, QColor("#9A3412"))
            sky.setColorAt(1.0, QColor("#1C1917"))
        elif bd == "sacred_kaaba":
            sky.setColorAt(0.0, QColor("#1E1B4B"))
            sky.setColorAt(0.45, QColor("#78350F"))
            sky.setColorAt(0.8, QColor("#D97706"))
            sky.setColorAt(1.0, QColor("#292524"))
        elif bd == "parted_sea":
            sky.setColorAt(0.0, QColor("#0F172A"))
            sky.setColorAt(0.4, QColor("#0369A1"))
            sky.setColorAt(1.0, QColor("#0C4A6E"))
        elif bd == "emerald_orchard":
            sky.setColorAt(0.0, QColor("#064E3B"))
            sky.setColorAt(0.48, QColor("#0F766E"))
            sky.setColorAt(0.75, QColor("#FEF3C7"))
            sky.setColorAt(1.0, QColor("#14532D"))
        elif bd == "egypt_palace":
            sky.setColorAt(0.0, QColor("#3B2214"))
            sky.setColorAt(0.45, QColor("#92400E"))
            sky.setColorAt(0.72, QColor("#F59E0B"))
            sky.setColorAt(1.0, QColor("#291A10"))
        elif bd == "crystal_court":
            sky.setColorAt(0.0, QColor("#1E1B4B"))
            sky.setColorAt(0.45, QColor("#0E7490"))
            sky.setColorAt(0.75, QColor("#67E8F9"))
            sky.setColorAt(1.0, QColor("#0F172A"))
        elif bd == "quiet_ruins":
            sky.setColorAt(0.0, QColor("#1E293B"))
            sky.setColorAt(0.55, QColor("#475569"))
            sky.setColorAt(0.8, QColor("#92400E"))
            sky.setColorAt(1.0, QColor("#1C1917"))
        elif bd == "oasis_valley":
            sky.setColorAt(0.0, QColor("#0C4A6E"))
            sky.setColorAt(0.45, QColor("#0EA5E9"))
            sky.setColorAt(0.72, QColor("#FDE68A"))
            sky.setColorAt(1.0, QColor("#78350F"))
        elif bd == "mountain_fortress":
            sky.setColorAt(0.0, QColor("#1E293B"))
            sky.setColorAt(0.5, QColor("#7C2D12"))
            sky.setColorAt(0.8, QColor("#D97706"))
            sky.setColorAt(1.0, QColor("#1C1917"))
        else:
            # cosmos_dawn / desert_gold / market_arch
            sky.setColorAt(0.0, QColor("#1E1B4B"))
            sky.setColorAt(0.38, QColor("#6D28D9" if bd == "cosmos_dawn" else "#78350F"))
            sky.setColorAt(0.68, QColor("#D97706"))
            sky.setColorAt(1.0, QColor("#291A10"))

        p.fillRect(QRectF(0, 0, w, h), sky)

        # Scene-specific rich architectural / natural midground
        p.setPen(Qt.PenStyle.NoPen)

        if bd == "garden_palace":
            # Tall sunlit windows on the right-center streaming warm daylight onto wooden parlor!
            # Wall vertical paneling lines
            p.setPen(QPen(QColor(255, 220, 175, 16), 1.0))
            for wx in range(0, int(w), 26):
                p.drawLine(QPointF(wx, 0), QPointF(wx, horizon))
            p.setPen(Qt.PenStyle.NoPen)
            # Floor
            fl = QLinearGradient(0, horizon, 0, h)
            fl.setColorAt(0.0, QColor("#4A301F"))
            fl.setColorAt(1.0, QColor("#1B120C"))
            p.fillRect(QRectF(0, horizon, w, h - horizon), fl)
            # Two tall luminous sunlit windows (right-center like reference image!)
            for wx_frac in (0.50, 0.72):
                wr = QRectF(w * wx_frac, h * 0.06, w * 0.17, h * 0.56)
                wg = QLinearGradient(wr.left(), wr.top(), wr.right(), wr.bottom())
                wg.setColorAt(0.0, QColor("#FFFBEB"))
                wg.setColorAt(0.5, QColor("#FDE68A"))
                wg.setColorAt(1.0, QColor("#D97706"))
                p.setBrush(wg)
                p.drawRoundedRect(wr, 8, 8)
                # Window panes & Islamic arch mullion
                p.setPen(QPen(QColor("#3B2416"), 5.0))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(wr, 8, 8)
                p.drawLine(QPointF(wr.center().x(), wr.top()), QPointF(wr.center().x(), wr.bottom()))
                for my in (0.33, 0.66):
                    p.drawLine(QPointF(wr.left(), wr.top() + wr.height() * my), QPointF(wr.right(), wr.top() + wr.height() * my))
                p.setPen(Qt.PenStyle.NoPen)
            # Bookshelf silhouette & warm hanging brass lantern
            p.setBrush(QColor("#291A10"))
            p.drawRoundedRect(QRectF(w * 0.34, h * 0.14, w * 0.12, h * 0.52), 4, 4)
            # Sunlit golden floor pool
            p.setBrush(QColor(253, 224, 71, 46))
            p.drawPolygon(QPolygonF([
                QPointF(w * 0.50, horizon),
                QPointF(w * 0.89, horizon),
                QPointF(w * 0.72, h * 0.85),
                QPointF(w * 0.34, h * 0.85),
            ]))

        elif bd == "sacred_kaaba":
            # Sunburst behind Kaaba
            gx, gy = w * 0.60, h * 0.44
            rg = QRadialGradient(gx, gy, w * 0.38)
            rg.setColorAt(0.0, QColor(254, 240, 138, 175))
            rg.setColorAt(0.5, QColor(245, 158, 11, 70))
            rg.setColorAt(1.0, QColor(245, 158, 11, 0))
            p.fillRect(QRectF(0, 0, w, h), rg)
            # Marble courtyard
            p.setBrush(QColor("#44403C"))
            p.drawRect(QRectF(0, horizon, w, h - horizon))
            # Distant arches
            p.setBrush(QColor(28, 25, 23, 180))
            for i in range(9):
                ax = i * (w / 8.0)
                p.drawChord(QRectF(ax - 20, horizon - 70, w / 8.0, 140), 0, 180 * 16)
            # Majestic Kaaba cube
            kw, kh = 148.0, 156.0
            kr = QRectF(gx - kw / 2, horizon - kh + 22, kw, kh)
            p.setBrush(QColor("#111827"))
            p.setPen(QPen(QColor("#F59E0B"), 1.6))
            p.drawRect(kr)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#F59E0B"))
            p.drawRect(QRectF(kr.left() + 2, kr.top() + 34, kw - 4, 15))
            p.setBrush(QColor("#D97706"))
            p.drawRoundedRect(QRectF(kr.left() + kw * 0.62, kr.top() + 68, 28, 52), 3, 3)

        elif bd == "storm":
            # Dark clouds over bare land, bending in the wind
            p.setPen(Qt.PenStyle.NoPen)
            for k, (cx, cy, size) in enumerate(((0.2, 0.16, 0.30), (0.52, 0.11, 0.36), (0.84, 0.18, 0.30))):
                drift = math.sin(self._phase * 0.35 + k) * w * 0.03
                p.setBrush(QColor(15, 23, 42, 200))
                for dx, dy, part in ((-0.5, 0.1, 0.7), (0.0, 0.0, 1.0), (0.5, 0.12, 0.75)):
                    r = size * w * 0.42 * part
                    p.drawEllipse(QPointF(cx * w + drift + dx * size * w * 0.6, cy * h + dy * h * 0.3), r, r * 0.5)
            for y, color in ((0.70, "#334155"), (0.80, "#292524")):
                land = QPainterPath()
                land.moveTo(0, h)
                land.lineTo(0, h * y)
                land.cubicTo(w * 0.3, h * (y - 0.1), w * 0.6, h * (y + 0.08), w, h * (y - 0.03))
                land.lineTo(w, h)
                p.setBrush(QColor(color))
                p.drawPath(land)
        elif bd == "ark_storm":
            # Rolling dark ocean + illuminated Ark gliding on waves
            water_y = h * 0.56
            # Distant storm mountain silhouettes
            p.setBrush(QColor("#0F172A"))
            p.drawPolygon(QPolygonF([QPointF(0, water_y), QPointF(w * 0.28, h * 0.30), QPointF(w * 0.52, water_y)]))
            p.drawPolygon(QPolygonF([QPointF(w * 0.55, water_y), QPointF(w * 0.82, h * 0.25), QPointF(w, water_y)]))
            # Glowing wooden Ark
            ax = w * 0.60
            ay = water_y - 12 + math.sin(self._phase) * 7.0
            hull = QPolygonF([
                QPointF(ax - 155, ay),
                QPointF(ax + 155, ay),
                QPointF(ax + 115, ay + 54),
                QPointF(ax - 115, ay + 54),
            ])
            p.setBrush(QColor("#78350F"))
            p.setPen(QPen(QColor("#F59E0B"), 1.6))
            p.drawPolygon(hull)
            p.setBrush(QColor("#92400E"))
            p.drawRoundedRect(QRectF(ax - 92, ay - 48, 184, 50), 8, 8)
            p.setPen(Qt.PenStyle.NoPen)
            # Warm lantern windows on the Ark
            for wx in (-62, -24, 14, 52):
                p.setBrush(QColor("#FDE047"))
                p.drawRoundedRect(QRectF(ax + wx, ay - 32, 20, 22), 4, 4)
            # Multi-layer animated ocean swells
            for layer, (col, yoff, amp) in enumerate([
                ("#0369A1", 22, 9), ("#0284C7", 44, 12), ("#0C4A6E", 68, 8)
            ]):
                p.setBrush(QColor(col))
                for i in range(-1, 10):
                    wx = i * (w / 7.5) + math.sin(self._phase + layer + i * 0.7) * amp
                    p.drawEllipse(QPointF(wx, water_y + yoff), w * 0.11, 28)

        elif bd == "parted_sea":
            # Dramatic parted sea walls + luminous golden dry path in center!
            cx = w * 0.60
            p.setBrush(QColor("#FDE68A"))
            p.drawPolygon(QPolygonF([
                QPointF(cx - 32, h * 0.22), QPointF(cx + 32, h * 0.22),
                QPointF(cx + 150, h), QPointF(cx - 150, h),
            ]))
            # Towering left and right ocean walls
            for side in (-1, 1):
                wg = QLinearGradient(cx + side * 60, 0, cx + side * 340, 0)
                wg.setColorAt(0.0, QColor("#38BDF8"))
                wg.setColorAt(0.35, QColor("#0284C7"))
                wg.setColorAt(1.0, QColor("#0F172A"))
                p.setBrush(wg)
                rx = (cx + 42) if side == 1 else 0
                rw = (w - rx) if side == 1 else (cx - 42)
                p.drawRoundedRect(QRectF(rx, h * 0.16 + math.sin(self._phase + side) * 5, rw, h * 0.85), 28, 28)

        elif bd == "deep_ocean":
            # Deep underwater cavern + glowing whale gliding serenely
            wx = w * 0.62 + sway * 1.4
            wy = h * 0.44 + math.sin(self._phase * 0.8) * 9.0
            # Light cone from surface
            p.setBrush(QColor(125, 211, 252, 42))
            p.drawPolygon(QPolygonF([QPointF(wx - 45, 0), QPointF(wx + 45, 0), QPointF(wx + 190, h), QPointF(wx - 190, h)]))
            p.setBrush(QColor("#0284C7"))
            p.drawEllipse(QPointF(wx, wy), 155, 64)
            p.drawPolygon(QPolygonF([
                QPointF(wx + 130, wy), QPointF(wx + 195, wy - 44), QPointF(wx + 185, wy + 26)
            ]))
            p.setBrush(QColor("#7DD3FC"))
            p.drawChord(QRectF(wx - 135, wy - 36, 230, 96), 195 * 16, 145 * 16)

        elif bd == "fire_sanctuary":
            # Glowing outer fire flames + serene cool emerald rose garden in center!
            cx = w * 0.60
            for fx in (w * 0.34, w * 0.42, w * 0.78, w * 0.88):
                fh = 135 + math.sin(self._phase * 1.6 + fx) * 18
                p.setBrush(QColor(249, 115, 22, 180))
                p.drawEllipse(QPointF(fx, horizon - fh * 0.35), 42, fh * 0.6)
                p.setBrush(QColor(253, 224, 71, 200))
                p.drawEllipse(QPointF(fx, horizon - fh * 0.2), 22, fh * 0.35)
            # Cool emerald sanctuary halo
            rg = QRadialGradient(cx, horizon - 30, 185)
            rg.setColorAt(0.0, QColor(16, 185, 129, 230))
            rg.setColorAt(0.6, QColor(6, 95, 70, 175))
            rg.setColorAt(1.0, QColor(6, 95, 70, 0))
            p.setBrush(rg)
            p.drawEllipse(QPointF(cx, horizon - 30), 185, 165)
            p.setBrush(QColor("#14532D"))
            p.drawChord(QRectF(cx - 150, horizon - 55, 300, 120), 0, 180 * 16)
            for fx, fy, col in ((-50, -18, "#FDA4AF"), (44, -22, "#FDE047"), (0, -34, "#A7F3D0"), (-18, -8, "#F9A8D4"), (24, -10, "#93C5FD")):
                p.setBrush(QColor(col))
                p.drawEllipse(QPointF(cx + fx, horizon + fy), 9, 9)

        elif bd == "sunlit_cave":
            # Cave silhouette framing starlit/sunlit valley opening
            cx = w * 0.62
            p.setBrush(QColor("#0F172A"))
            p.drawRect(QRectF(0, 0, w, h))
            # Glowing cave archway opening
            arch = QRadialGradient(cx, h * 0.42, h * 0.46)
            arch.setColorAt(0.0, QColor("#FDE68A"))
            arch.setColorAt(0.45, QColor("#0EA5E9"))
            arch.setColorAt(1.0, QColor("#1E3A8A"))
            p.setBrush(arch)
            p.drawChord(QRectF(cx - 210, h * 0.08, 420, h * 0.96), 0, 180 * 16)
            # Distant soft hills visible through cave mouth
            p.setBrush(QColor("#1E293B"))
            p.drawChord(QRectF(cx - 240, horizon - 28, 320, 140), 0, 180 * 16)
            p.drawChord(QRectF(cx - 40, horizon - 18, 280, 120), 0, 180 * 16)

        elif bd in ("egypt_palace", "crystal_court", "market_arch"):
            # Grand colonnade of sunlit golden / crystal arches!
            p.setBrush(QColor("#1E293B" if bd == "crystal_court" else "#3B2214"))
            p.drawRect(QRectF(0, horizon, w, h - horizon))
            pillar_col = QColor("#38BDF8" if bd == "crystal_court" else "#B45309")
            for i in range(5):
                px = w * (0.28 + i * 0.16)
                p.setBrush(QColor(pillar_col.red(), pillar_col.green(), pillar_col.blue(), 165))
                p.drawRect(QRectF(px, h * 0.10, 26, horizon - h * 0.10))
                if i < 4:
                    p.setPen(QPen(QColor("#FDE68A"), 3.0))
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.drawArc(QRectF(px + 13, h * 0.06, w * 0.16, 130), 0, 180 * 16)
                    p.setPen(Qt.PenStyle.NoPen)
            # Reflective crystal pool or warm sunlit floor
            if bd == "crystal_court":
                p.setBrush(QColor(103, 232, 249, 55))
                p.drawEllipse(QPointF(w * 0.62, horizon + 28), 220, 42)

        elif bd == "mountain_fortress":
            # Towering twin cliffs + glowing forged barrier wall
            p.setBrush(QColor("#1E293B"))
            p.drawPolygon(QPolygonF([QPointF(0, h), QPointF(w * 0.25, h * 0.12), QPointF(w * 0.52, h)]))
            p.drawPolygon(QPolygonF([QPointF(w * 0.68, h), QPointF(w * 0.88, h * 0.10), QPointF(w, h)]))
            # Iron & copper barrier between cliffs
            p.setBrush(QColor("#B45309"))
            p.drawRect(QRectF(w * 0.48, h * 0.28, w * 0.24, h * 0.55))
            p.setPen(QPen(QColor("#FDE047"), 2.0))
            for wy in range(int(h * 0.34), int(h * 0.78), 26):
                p.drawLine(QPointF(w * 0.48, wy), QPointF(w * 0.72, wy))
            p.setPen(Qt.PenStyle.NoPen)

        else:
            # cosmos_dawn, desert_gold, oasis_valley, emerald_orchard, quiet_ruins
            # Glowing sun / crescent
            sx, sy = w * 0.66, h * 0.28
            sg = QRadialGradient(sx, sy, 145)
            sg.setColorAt(0.0, QColor(254, 249, 195, 220))
            sg.setColorAt(0.4, QColor(251, 191, 36, 95))
            sg.setColorAt(1.0, QColor(251, 191, 36, 0))
            p.setBrush(sg)
            p.drawEllipse(QPointF(sx, sy), 145, 145)
            p.setBrush(QColor("#FEF08A"))
            p.drawEllipse(QPointF(sx, sy), 34, 34)
            # Rolling layered hills / dunes
            hill_c1 = "#065F46" if bd == "emerald_orchard" else ("#92400E" if bd == "desert_gold" else "#1E293B")
            hill_c2 = "#15803D" if bd == "emerald_orchard" else ("#B45309" if bd == "desert_gold" else "#0F766E")
            p.setBrush(QColor(hill_c1))
            p.drawChord(QRectF(-w * 0.1, horizon - 75, w * 0.75, 240), 0, 180 * 16)
            p.setBrush(QColor(hill_c2))
            p.drawChord(QRectF(w * 0.35, horizon - 55, w * 0.80, 220), 0, 180 * 16)
            # Oasis stream or date palms
            if bd in ("oasis_valley", "emerald_orchard"):
                p.setBrush(QColor("#38BDF8"))
                p.drawEllipse(QPointF(w * 0.64, horizon + 18), 190, 26)
                for px in (w * 0.46, w * 0.78):
                    p.setPen(QPen(QColor("#78350F"), 9.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                    p.drawLine(QPointF(px, horizon + 12), QPointF(px + 12, horizon - 92))
                    p.setPen(QPen(QColor("#16A34A"), 5.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                    for ang in (-155, -125, -60, -25, 15, 170):
                        rad = math.radians(ang)
                        p.drawLine(QPointF(px + 12, horizon - 92), QPointF(px + 12 + 52 * math.cos(rad), horizon - 92 + 30 * math.sin(rad)))
                    p.setPen(Qt.PenStyle.NoPen)

    # ------------------------------------------------------------------ 2. Volumetric Sunbeams
    def _draw_volumetric_beams(self, p: QPainter, w: float, h: float) -> None:
        p.setPen(Qt.PenStyle.NoPen)
        pulse = 0.78 + 0.22 * math.sin(self._phase * 0.65)
        alpha = int(38 * pulse)
        beam_col = QColor(254, 240, 138, alpha) if self._ambient_fx != "bubbles" else QColor(125, 211, 252, alpha)
        for bx in (0.48, 0.66, 0.82):
            bg = QLinearGradient(w * bx, 0, w * (bx - 0.25), h * 0.88)
            bg.setColorAt(0.0, beam_col)
            bg.setColorAt(1.0, QColor(beam_col.red(), beam_col.green(), beam_col.blue(), 0))
            p.setBrush(bg)
            p.drawPolygon(QPolygonF([
                QPointF(w * bx, 0),
                QPointF(w * (bx + 0.11), 0),
                QPointF(w * (bx - 0.14), h * 0.90),
                QPointF(w * (bx - 0.28), h * 0.90),
            ]))

    # ------------------------------------------------------------------ 3. Ambient Particles
    def _draw_particles(self, p: QPainter, w: float, h: float) -> None:
        fx = self._ambient_fx
        for (ux, uy, spd, off, sz) in self._particles:
            t = self._phase * 0.18 * spd + off
            if fx == "rain_waves":
                px = ((ux * w - t * 240) % (w + 60)) - 30
                py = ((uy * h + t * 420) % (h + 40)) - 20
                p.setPen(QPen(QColor(186, 230, 253, 125), 1.4))
                p.drawLine(QPointF(px, py), QPointF(px - 8, py + 18))
            elif fx == "stars":
                px, py = ux * w, uy * h * 0.56
                tw = 0.35 + 0.65 * abs(math.sin(self._phase * spd + off))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(254, 249, 195, int(230 * tw)))
                p.drawEllipse(QPointF(px, py), sz * 0.75 * tw, sz * 0.75 * tw)
            elif fx == "birds":
                if sz < 3.6:
                    continue
                px = ((ux * w + t * 75) % (w + 80)) - 40
                py = uy * h * 0.36 + 26 + math.sin(self._phase * 1.4 + off) * 10
                wing = math.sin(self._phase * 2.5 + off) * 5.0
                p.setPen(QPen(QColor(254, 243, 199, 190), 2.0))
                p.drawLine(QPointF(px - 9, py + wing), QPointF(px, py - 3))
                p.drawLine(QPointF(px, py - 3), QPointF(px + 9, py + wing))
            elif fx == "bubbles":
                px = ux * w + math.sin(t * 2.2) * 14
                py = h - ((uy * h + t * 90) % h)
                p.setPen(QPen(QColor(186, 230, 253, 145), 1.2))
                p.setBrush(QColor(186, 230, 253, 35))
                p.drawEllipse(QPointF(px, py), sz * 1.3, sz * 1.3)
            elif fx == "embers_petals":
                px = ux * w + math.sin(t * 2.0) * 18
                py = h - ((uy * h + t * 110) % h)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(253, 186, 116, 185))
                p.drawEllipse(QPointF(px, py), sz * 0.9, sz * 0.9)
            else:
                # sunbeams / fireflies / dust_motes
                px = ux * w + math.sin(t * 1.4) * 22
                py = (uy * h * 0.72) + math.cos(t * 1.1) * 14
                glow = 0.4 + 0.6 * abs(math.sin(self._phase * spd + off))
                col = QColor(167, 243, 208, int(195 * glow)) if fx == "fireflies" else QColor(254, 240, 138, int(175 * glow))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(col)
                p.drawEllipse(QPointF(px, py), sz * glow, sz * glow)

    # ------------------------------------------------------------------ 4. Animated Storyteller Guide (Hakawātī)
    def _draw_narrator_guide(self, p: QPainter, w: float, h: float) -> None:
        """Friendly classical Arabic storyteller guide standing on the left (breathing, blinking, speaking!)."""
        nx = w * 0.21
        base_y = h * 0.80
        breath = math.sin(self._phase * 0.9) * 3.2
        speak_wave = abs(math.sin(self._phase * 3.8)) if self._speaking else 0.0
        blink = (math.sin(self._phase * 0.42) > 0.97)

        p.save()
        # Subtle golden aura behind storyteller when speaking
        aura_r = 125 + speak_wave * 18
        ag = QRadialGradient(nx, base_y - 145 + breath, aura_r)
        ag.setColorAt(0.0, QColor(253, 224, 71, 68 if self._speaking else 32))
        ag.setColorAt(1.0, QColor(253, 224, 71, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(ag)
        p.drawEllipse(QPointF(nx, base_y - 145 + breath), aura_r, aura_r)

        # Flowing scholarly robe (emerald-indigo velvet + gold trim)
        robe_top = base_y - 170 + breath
        robe = QPolygonF([
            QPointF(nx - 52, robe_top),
            QPointF(nx + 52, robe_top),
            QPointF(nx + 76, base_y + 45),
            QPointF(nx - 76, base_y + 45),
        ])
        rg = QLinearGradient(nx - 60, robe_top, nx + 60, base_y + 40)
        rg.setColorAt(0.0, QColor("#1E3A5F"))
        rg.setColorAt(0.55, QColor("#0F766E"))
        rg.setColorAt(1.0, QColor("#134E4A"))
        p.setBrush(rg)
        p.setPen(QPen(QColor("#F59E0B"), 2.0))
        p.drawPolygon(robe)

        # Inner cream jubbah & golden sash
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#FEF3C7"))
        p.drawPolygon(QPolygonF([
            QPointF(nx - 18, robe_top + 2),
            QPointF(nx + 18, robe_top + 2),
            QPointF(nx + 28, base_y + 45),
            QPointF(nx - 28, base_y + 45),
        ]))
        p.setBrush(QColor("#D97706"))
        p.drawRect(QRectF(nx - 48, robe_top + 68, 96, 12))

        # Head + gentle scholarly smile & animated speaking mouth
        head_y = robe_top - 34
        p.setBrush(QColor("#E8BA92"))
        p.setPen(QPen(QColor("#92400E"), 1.3))
        p.drawEllipse(QPointF(nx, head_y), 31, 35)

        # Neat scholarly beard
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#334155"))
        p.drawChord(QRectF(nx - 29, head_y - 4, 58, 44), 195 * 16, 150 * 16)

        # Eyes (gentle blink)
        p.setBrush(QColor("#0F172A"))
        if blink:
            p.setPen(QPen(QColor("#0F172A"), 2.0))
            p.drawLine(QPointF(nx - 14, head_y - 5), QPointF(nx - 6, head_y - 5))
            p.drawLine(QPointF(nx + 6, head_y - 5), QPointF(nx + 14, head_y - 5))
        else:
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(nx - 10, head_y - 5), 3.2, 3.6)
            p.drawEllipse(QPointF(nx + 10, head_y - 5), 3.2, 3.6)

        # Animated speaking mouth / warm smile
        if self._speaking and speak_wave > 0.25:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#7C2D12"))
            p.drawEllipse(QPointF(nx, head_y + 13), 5.5, 2.2 + speak_wave * 3.2)
        else:
            p.setPen(QPen(QColor("#7C2D12"), 2.0))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawArc(QRectF(nx - 9, head_y + 6, 18, 10), 200 * 16, 140 * 16)

        # Classical white-and-gold scholarly turban (ʿImāma)
        p.setPen(QPen(QColor("#D97706"), 1.6))
        p.setBrush(QColor("#FFFBEB"))
        p.drawEllipse(QPointF(nx, head_y - 26), 37, 20)
        p.drawEllipse(QPointF(nx, head_y - 34), 30, 15)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#F59E0B"))
        p.drawEllipse(QPointF(nx, head_y - 30), 6, 6)

        # Right arm holding an illuminated story book / glowing manuscript
        book_y = robe_top + 66 - speak_wave * 5.0
        p.setBrush(QColor("#7C2D12"))
        p.setPen(QPen(QColor("#FDE047"), 1.8))
        p.drawRoundedRect(QRectF(nx + 18, book_y, 52, 36), 5, 5)
        p.setBrush(QColor("#FFFBEB"))
        p.drawRect(QRectF(nx + 23, book_y + 4, 42, 28))
        # Tiny narrator badge caption on left shoulder halo
        p.restore()

    # ------------------------------------------------------------------ 5. Velvet Cinema Veil, Moon Emblem & Filigree
    def _draw_cinema_dialogue_veil(self, p: QPainter, w: float, h: float) -> None:
        # Smooth dark velvet fade over bottom 38% (matches reference image's translucent bottom dialogue strip!)
        veil_top = h * 0.56
        vg = QLinearGradient(0, veil_top, 0, h)
        vg.setColorAt(0.0, QColor(8, 11, 20, 0))
        vg.setColorAt(0.24, QColor(10, 14, 24, 208))
        vg.setColorAt(1.0, QColor(8, 11, 20, 244))
        p.setPen(Qt.PenStyle.NoPen)
        p.fillRect(QRectF(0, veil_top, w, h - veil_top), vg)

        # Glowing Ornamental Moon-Wreath Medallion on bottom-left (direct homage to reference image!)
        mx, my = 52.0, h - 102.0
        mr = 28.0 + (2.0 * abs(math.sin(self._phase * 2.4)) if self._speaking else 0.0)
        mg = QRadialGradient(mx, my, mr + 14)
        mg.setColorAt(0.0, QColor(254, 240, 138, 95 if self._speaking else 48))
        mg.setColorAt(1.0, QColor(254, 240, 138, 0))
        p.setBrush(mg)
        p.drawEllipse(QPointF(mx, my), mr + 14, mr + 14)

        p.setBrush(QColor(15, 23, 42, 210))
        p.setPen(QPen(QColor("#FDE68A"), 2.0))
        p.drawEllipse(QPointF(mx, my), mr, mr)

        # Crescent icon + scene counter inside medallion
        p.setPen(QColor("#FEF08A"))
        p.setFont(QFont("DejaVu Sans", 10, QFont.Weight.Bold))
        p.drawText(QRectF(mx - 26, my - 14, 52, 28), Qt.AlignmentFlag.AlignCenter, f"{self._scene_idx + 1}/{self._scene_total}")

        # Delicate centered golden filigree flourish above bottom MENU bar (just like reference image!)
        fy = h - 50.0
        cx = w * 0.50
        p.setPen(QPen(QColor(253, 230, 138, 165), 1.4))
        p.drawLine(QPointF(cx - 150, fy), QPointF(cx - 22, fy))
        p.drawLine(QPointF(cx + 22, fy), QPointF(cx + 150, fy))
        # Center diamond ornament
        p.setBrush(QColor("#FDE68A"))
        p.drawPolygon(QPolygonF([
            QPointF(cx, fy - 6), QPointF(cx + 8, fy), QPointF(cx, fy + 6), QPointF(cx - 8, fy)
        ]))
        for dx in (-18, 18):
            p.drawEllipse(QPointF(cx + dx, fy), 2.5, 2.5)
