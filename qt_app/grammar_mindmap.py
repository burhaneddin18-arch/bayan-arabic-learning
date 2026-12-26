"""
Interactive Visual Grammar Mindmap Widget for Bayan v8.0.0 (Stufe B & Stufe C).

Renders a crisp, organic, color-coded radial Mindmap with smooth cubic Bezier
branches, glowing illuminated central medallion, clickable leaf cards, and hover
feedback. Supports two modes:
  1. Chapter / Unit Mindmap: Central topic -> 4-5 color-coded branches -> clickable
     Arabic + German leaf nodes (clicking emits node_selected & triggers local voice!).
  2. Book Overview Mindmap: Central 'Sharḥ Ibn ʿAqīl' medallion -> all 12 Parts
     (6 left, 6 right) -> clicking any Part emits part_selected(part_id) to jump right in!
"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QMouseEvent,
    QPainter,
    QPainterPath,
    QPen,
)
from PySide6.QtWidgets import QWidget


class GrammarMindmapWidget(QWidget):
    """Interactive Bezier-curved Grammar Mindmap canvas for Arabic grammar visualization."""

    node_selected = Signal(dict)  # Emits node payload {"ar", "de", "detail_de", "detail_ar", "color"}
    part_selected = Signal(str)   # Emits part_id when clicking a part in 12-Part Overview mode

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.lang: str = "de"
        self.dark_mode: bool = False
        self.view_mode: str = "chapter"  # "chapter" | "overview"

        self._mindmap: dict[str, Any] = {}
        self._parts: list[dict[str, Any]] = []
        self._active_part_id: str = ""
        self._hit_items: list[tuple[QRectF, str, Any]] = []  # (rect, kind, payload)
        self._hovered_key: str = ""
        self._selected_key: str = ""

        self.setMouseTracking(True)
        self.setMinimumSize(880, 470)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    # ------------------------------------------------------------------ Public API
    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.update()

    def set_dark_mode(self, dark: bool) -> None:
        self.dark_mode = dark
        self.update()

    def set_chapter_mindmap(self, mindmap: dict[str, Any]) -> None:
        self.view_mode = "chapter"
        self._mindmap = dict(mindmap or {})
        self._selected_key = ""
        # Compute comfortable canvas height based on max leaf count per side
        branches = self._mindmap.get("branches", [])
        left_n = sum(max(1, len(b.get("nodes", []))) for b in branches if b.get("side") == "left")
        right_n = sum(max(1, len(b.get("nodes", []))) for b in branches if b.get("side") != "left")
        needed_h = max(460, max(left_n, right_n) * 62 + 80)
        self.setMinimumHeight(needed_h)
        self.updateGeometry()
        self.update()

    def set_overview_parts(self, parts: list[dict[str, Any]], active_part_id: str = "") -> None:
        self.view_mode = "overview"
        self._parts = list(parts or [])
        self._active_part_id = active_part_id
        self._selected_key = active_part_id
        self.setMinimumHeight(500)
        self.updateGeometry()
        self.update()

    # ------------------------------------------------------------------ Mouse Interaction
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        pos = event.position()
        hit_key = ""
        for rect, kind, payload in self._hit_items:
            if rect.contains(pos):
                hit_key = payload.get("_key", "") if isinstance(payload, dict) else str(payload)
                break
        if hit_key != self._hovered_key:
            self._hovered_key = hit_key
            self.update()
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position()
            for rect, kind, payload in self._hit_items:
                if rect.contains(pos):
                    if kind == "part":
                        pid = str(payload)
                        self._selected_key = pid
                        self._active_part_id = pid
                        self.update()
                        self.part_selected.emit(pid)
                    elif kind == "node" and isinstance(payload, dict):
                        self._selected_key = payload.get("_key", "")
                        self.update()
                        self.node_selected.emit(payload)
                    return
        super().mousePressEvent(event)

    # ------------------------------------------------------------------ Painting
    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._hit_items.clear()

        w = float(self.width())
        h = float(self.height())
        rect = QRectF(1.0, 1.0, w - 2.0, h - 2.0)

        # Background canvas (warm parchment in light mode, rich deep slate in dark mode)
        bg = QLinearGradient(0, 0, w, h)
        if self.dark_mode:
            bg.setColorAt(0.0, QColor("#111827"))
            bg.setColorAt(1.0, QColor("#1E293B"))
        else:
            bg.setColorAt(0.0, QColor("#FFFDF8"))
            bg.setColorAt(1.0, QColor("#F5EFE4"))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(bg)
        p.drawRoundedRect(rect, 16.0, 16.0)

        # Subtle dot-grid background for a crisp mindmap studio feel
        dot_col = QColor(255, 255, 255, 16) if self.dark_mode else QColor(120, 90, 55, 22)
        p.setBrush(dot_col)
        step = 26
        for gx in range(20, int(w) - 16, step):
            for gy in range(20, int(h) - 16, step):
                p.drawEllipse(QPointF(float(gx), float(gy)), 1.1, 1.1)

        if self.view_mode == "overview":
            self._paint_overview(p, w, h)
        else:
            self._paint_chapter(p, w, h)

        # Outer border — ALWAYS NoBrush!
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#334155") if self.dark_mode else QColor("#DDD2C0"), 1.4))
        p.drawRoundedRect(rect, 16.0, 16.0)
        p.end()

    # ------------------------------------------------------------------ Bezier Helper
    def _draw_curve(self, p: QPainter, start: QPointF, end: QPointF, color: QColor, width: float = 2.4) -> None:
        path = QPainterPath(start)
        dx = (end.x() - start.x()) * 0.52
        c1 = QPointF(start.x() + dx, start.y())
        c2 = QPointF(end.x() - dx, end.y())
        path.cubicTo(c1, c2, end)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(color, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawPath(path)

    # ------------------------------------------------------------------ Chapter Mindmap Layout
    def _paint_chapter(self, p: QPainter, w: float, h: float) -> None:
        mm = self._mindmap
        branches = mm.get("branches", [])
        if not branches:
            return

        cx = w * 0.5
        cy = h * 0.5
        accent = QColor(mm.get("accent", "#B45309"))

        # Split branches left vs right
        left_branches = [b for b in branches if b.get("side") == "left"]
        right_branches = [b for b in branches if b.get("side") != "left"]

        center_w = min(216.0, w * 0.23)
        center_h = 98.0
        center_rect = QRectF(cx - center_w * 0.5, cy - center_h * 0.5, center_w, center_h)

        # Paint both sides BEFORE center medallion so curves emerge cleanly from behind center
        self._paint_branch_side(p, left_branches, center_rect, is_right=False, w=w, h=h)
        self._paint_branch_side(p, right_branches, center_rect, is_right=True, w=w, h=h)

        # Central Illuminated Medallion
        halo = QColor(accent)
        halo.setAlpha(45)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(halo)
        p.drawRoundedRect(center_rect.adjusted(-6, -6, 6, 6), 22.0, 22.0)

        p.setBrush(accent)
        p.setPen(QPen(QColor("#FDE68A"), 2.2))
        p.drawRoundedRect(center_rect, 18.0, 18.0)

        p.setPen(QColor("#FFFFFF"))
        p.setFont(QFont("Amiri", 14, QFont.Weight.Bold))
        p.drawText(
            QRectF(center_rect.left() + 8, center_rect.top() + 8, center_rect.width() - 16, 36),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
            mm.get("center_ar", ""),
        )
        p.setPen(QColor("#FEF3C7"))
        p.setFont(QFont("DejaVu Sans", 8, QFont.Weight.Bold))
        p.drawText(
            QRectF(center_rect.left() + 10, center_rect.top() + 46, center_rect.width() - 20, 44),
            Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
            mm.get("center_de", ""),
        )

    def _paint_branch_side(
        self,
        p: QPainter,
        branches: list[dict[str, Any]],
        center_rect: QRectF,
        *,
        is_right: bool,
        w: float,
        h: float,
    ) -> None:
        if not branches:
            return

        # Allocate vertical space proportional to leaf count so nodes NEVER collide!
        weights = [max(1, len(b.get("nodes", []))) for b in branches]
        total_weight = float(sum(weights))
        pad_top = 24.0
        pad_bot = 24.0
        avail_h = max(200.0, h - pad_top - pad_bot)

        # Horizontal column positions
        side_span = (w - center_rect.width()) * 0.5
        branch_w = min(136.0, max(106.0, side_span * 0.34))
        leaf_w = min(210.0, max(140.0, side_span * 0.50))

        if is_right:
            bx = center_rect.right() + side_span * 0.09
            lx = bx + branch_w + side_span * 0.07
            anchor_c = QPointF(center_rect.right(), center_rect.center().y())
        else:
            bx = center_rect.left() - side_span * 0.09 - branch_w
            lx = bx - side_span * 0.07 - leaf_w
            anchor_c = QPointF(center_rect.left(), center_rect.center().y())

        cur_y = pad_top
        for b_idx, br in enumerate(branches):
            wgt = weights[b_idx]
            band_h = avail_h * (wgt / total_weight)
            br_cy = cur_y + band_h * 0.5
            col = QColor(br.get("color", "#B45309"))

            br_h = 44.0
            br_rect = QRectF(bx, br_cy - br_h * 0.5, branch_w, br_h)

            # Main Bezier curve from center to branch pill
            anchor_br_in = QPointF(br_rect.left() if is_right else br_rect.right(), br_cy)
            self._draw_curve(p, anchor_c, anchor_br_in, col, width=2.8)

            # Secondary curves & leaf cards
            nodes = br.get("nodes", [])
            n_nodes = max(1, len(nodes))
            leaf_h = min(48.0, max(36.0, (band_h - 10.0) / n_nodes - 6.0))
            step_y = band_h / n_nodes
            anchor_br_out = QPointF(br_rect.right() if is_right else br_rect.left(), br_cy)

            for n_idx, nd in enumerate(nodes):
                ny = cur_y + step_y * (n_idx + 0.5)
                leaf_rect = QRectF(lx, ny - leaf_h * 0.5, leaf_w, leaf_h)
                anchor_leaf = QPointF(leaf_rect.left() if is_right else leaf_rect.right(), ny)

                curve_col = QColor(col)
                curve_col.setAlpha(185)
                self._draw_curve(p, anchor_br_out, anchor_leaf, curve_col, width=1.8)

                node_key = f"{br.get('id', b_idx)}_{n_idx}"
                payload = dict(nd)
                payload["_key"] = node_key
                payload["color"] = br.get("color", "#B45309")
                payload["branch_title"] = br.get("title_ar" if self.lang == "ar" else "title_de", "")
                self._hit_items.append((leaf_rect, "node", payload))

                is_sel = (self._selected_key == node_key)
                is_hov = (self._hovered_key == node_key)

                # Leaf card fill
                if is_sel:
                    fill_c = QColor(col)
                    fill_c.setAlpha(44 if not self.dark_mode else 95)
                elif is_hov:
                    fill_c = QColor("#FEF3C7") if not self.dark_mode else QColor("#334155")
                else:
                    fill_c = QColor("#FFFFFF") if not self.dark_mode else QColor("#1E293B")

                p.setBrush(fill_c)
                p.setPen(QPen(col, 2.4 if (is_sel or is_hov) else 1.3))
                p.drawRoundedRect(leaf_rect, 10.0, 10.0)

                # Leaf Arabic headline + German/secondary subtitle
                ar_txt = nd.get("ar", "")
                de_txt = nd.get("de", "")
                if ar_txt and de_txt:
                    p.setPen(QColor("#F8FAFC") if self.dark_mode else QColor("#1C1917"))
                    p.setFont(QFont("Amiri", 11, QFont.Weight.Bold))
                    p.drawText(
                        QRectF(leaf_rect.left() + 7, leaf_rect.top() + 2, leaf_rect.width() - 14, leaf_h * 0.54),
                        Qt.AlignmentFlag.AlignCenter,
                        ar_txt[:34] + ("…" if len(ar_txt) > 34 else ""),
                    )
                    p.setPen(QColor("#CBD5E1") if self.dark_mode else QColor("#57534E"))
                    p.setFont(QFont("DejaVu Sans", 8))
                    p.drawText(
                        QRectF(leaf_rect.left() + 7, leaf_rect.top() + leaf_h * 0.52, leaf_rect.width() - 14, leaf_h * 0.44),
                        Qt.AlignmentFlag.AlignCenter,
                        de_txt[:32] + ("…" if len(de_txt) > 32 else ""),
                    )
                else:
                    p.setPen(QColor("#F8FAFC") if self.dark_mode else QColor("#1C1917"))
                    p.setFont(QFont("Amiri" if ar_txt else "DejaVu Sans", 10, QFont.Weight.Bold))
                    p.drawText(leaf_rect.adjusted(6, 2, -6, -2), Qt.AlignmentFlag.AlignCenter, ar_txt or de_txt)

            # Branch Category Pill (drawn on top of curve endpoints)
            p.setBrush(col)
            p.setPen(QPen(QColor("#FFFDF8") if not self.dark_mode else QColor("#0F172A"), 1.5))
            p.drawRoundedRect(br_rect, 12.0, 12.0)

            b_title = br.get("title_ar" if self.lang == "ar" else "title_de", "")
            p.setPen(QColor("#FFFFFF"))
            p.setFont(QFont("Amiri" if self.lang == "ar" else "DejaVu Sans", 10 if self.lang == "ar" else 8, QFont.Weight.Bold))
            p.drawText(br_rect.adjusted(6, 2, -6, -2), Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap, b_title)

            cur_y += band_h

    # ------------------------------------------------------------------ 12-Part Book Overview Mindmap
    def _paint_overview(self, p: QPainter, w: float, h: float) -> None:
        parts = self._parts
        if not parts:
            return

        cx = w * 0.5
        cy = h * 0.5
        center_w = min(226.0, w * 0.24)
        center_h = 96.0
        center_rect = QRectF(cx - center_w * 0.5, cy - center_h * 0.5, center_w, center_h)

        left_parts = parts[6:12]   # Teile 7–12 on left
        right_parts = parts[0:6]   # Teile 1–6 on right

        for is_right, group in ((True, right_parts), (False, left_parts)):
            n = max(1, len(group))
            pad = 26.0
            step = (h - pad * 2.0) / n
            side_w = (w - center_w) * 0.5
            card_w = min(285.0, max(195.0, side_w * 0.78))
            card_h = min(56.0, step - 12.0)
            tx = center_rect.right() + side_w * 0.14 if is_right else center_rect.left() - side_w * 0.14 - card_w
            anchor_c = QPointF(center_rect.right() if is_right else center_rect.left(), cy)

            for idx, pt in enumerate(group):
                py = pad + step * (idx + 0.5)
                card = QRectF(tx, py - card_h * 0.5, card_w, card_h)
                col = QColor(pt.get("accent", "#B45309"))
                anchor_pt = QPointF(card.left() if is_right else card.right(), py)
                self._draw_curve(p, anchor_c, anchor_pt, col, width=2.4)

                pid = pt["id"]
                self._hit_items.append((card, "part", pid))
                is_sel = (pid == self._active_part_id or pid == self._selected_key)
                is_hov = (pid == self._hovered_key)

                if is_sel:
                    fill_c = QColor(col)
                    fill_c.setAlpha(42 if not self.dark_mode else 100)
                elif is_hov:
                    fill_c = QColor("#FEF3C7") if not self.dark_mode else QColor("#334155")
                else:
                    fill_c = QColor("#FFFFFF") if not self.dark_mode else QColor("#1E293B")

                p.setBrush(fill_c)
                p.setPen(QPen(col, 2.5 if (is_sel or is_hov) else 1.5))
                p.drawRoundedRect(card, 12.0, 12.0)

                # Accent stripe
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(col)
                stripe_x = card.left() if is_right else card.right() - 7
                p.drawRoundedRect(QRectF(stripe_x, card.top() + 5, 7, card.height() - 10), 3, 3)

                # Title AR + DE (cleanly elided so text never clips against borders)
                text_w = int(card.width() - 26)
                p.setPen(QColor("#F8FAFC") if self.dark_mode else QColor("#1C1917"))
                p.setFont(QFont("Amiri", 11, QFont.Weight.Bold))
                ar_elided = p.fontMetrics().elidedText(pt.get("title_ar", ""), Qt.TextElideMode.ElideRight, text_w)
                p.drawText(
                    QRectF(card.left() + 13, card.top() + 3, float(text_w), 24),
                    Qt.AlignmentFlag.AlignCenter,
                    ar_elided,
                )
                p.setPen(QColor("#CBD5E1") if self.dark_mode else QColor("#57534E"))
                p.setFont(QFont("DejaVu Sans", 8, QFont.Weight.Bold))
                de_elided = p.fontMetrics().elidedText(pt.get("title_de", ""), Qt.TextElideMode.ElideRight, text_w)
                p.drawText(
                    QRectF(card.left() + 13, card.top() + 27, float(text_w), 22),
                    Qt.AlignmentFlag.AlignCenter,
                    de_elided,
                )

        # Center Book Medallion
        center_rect = QRectF(cx - center_w * 0.5, cy - 54.0, center_w, 108.0)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(180, 83, 9, 55))
        p.drawRoundedRect(center_rect.adjusted(-7, -7, 7, 7), 24, 24)

        p.setBrush(QColor("#92400E"))
        p.setPen(QPen(QColor("#FDE68A"), 2.4))
        p.drawRoundedRect(center_rect, 18.0, 18.0)

        p.setPen(QColor("#FFFFFF"))
        p.setFont(QFont("Amiri", 14, QFont.Weight.Bold))
        p.drawText(
            QRectF(center_rect.left() + 8, center_rect.top() + 8, center_rect.width() - 16, 26),
            Qt.AlignmentFlag.AlignCenter,
            "شَرْحُ ابْنِ عَقِيلٍ",
        )
        p.setFont(QFont("Amiri", 12, QFont.Weight.Bold))
        p.drawText(
            QRectF(center_rect.left() + 8, center_rect.top() + 34, center_rect.width() - 16, 24),
            Qt.AlignmentFlag.AlignCenter,
            "أَلْفِيَّةُ ابْنِ مَالِكٍ",
        )
        p.setPen(QColor("#FDE68A"))
        p.setFont(QFont("DejaVu Sans", 8, QFont.Weight.Bold))
        p.drawText(
            QRectF(center_rect.left() + 8, center_rect.top() + 62, center_rect.width() - 16, 36),
            Qt.AlignmentFlag.AlignCenter,
            "12 Hauptteile · 68 Kapitel\n(Klicken zum Filtern)",
        )
