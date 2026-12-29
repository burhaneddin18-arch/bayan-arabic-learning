"""
Tab 9: Visual-Novel Cinema for ALL 30 Full Quranic Stories (قِصَصُ القُرْآنِ الكَرِيمِ) — Bayan v12.0.0.

Distinct Visual-Novel Storybook UI format inspired by illustrated cinematic storytellers:
- Full-bleed animated canvas (QuranVisualNovelCanvas) with 16 handcrafted worlds,
  volumetric sunbeams, drifting particles, smooth scene transitions & animated Hakawātī guide
- Floating Top-Right Discovery Toasts ('Neue Notiz', 'Neues Wort entdeckt', 'Gelehrten-Notiz')
- Translucent dark velvet bottom storytelling bar with glowing moon-wreath emblem,
  live Arabic word-by-word Audio Highlighter, instant Mouse-Hover Scholarly Word Popover
  (Ibn ʿAqīl, al-Chalīl, as-Suyūṭī, ar-Rāghib, Sībawaih, Ibn Hischām), German narration
  and golden filigree MENU bar!
- Glassmorphic slide-over drawers for browsing all 30 full 8-scene stories (240 scenes)
  or reading the complete 8-scene chapter text & collected scholarly notes at once.
"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QPoint, QRect, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QMouseEvent
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app.learning import Timings
from app.models import ProgressUpdateRequest
from app.template_store import TemplateStore
from qt_app.audio_engine import OfflineAudioEngine
from qt_app.quran_visual_novel_stage import QuranVisualNovelCanvas
from qt_app.quran_word_popover import QuranWordHoverPopover


class RTLFlowLayout(QLayout):
    """Right-to-left wrapping FlowLayout so vocalized Arabic words read naturally right-to-left."""

    def __init__(self, parent: QWidget | None = None, margin: int = 2, h_spacing: int = 6, v_spacing: int = 5) -> None:
        super().__init__(parent)
        self._items: list[Any] = []
        self._h_space = h_spacing
        self._v_space = v_spacing
        self.setContentsMargins(margin, margin, margin, margin)

    def addItem(self, item) -> None:
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, index: int):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index: int):
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self) -> Qt.Orientation:
        return Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return self._do_layout(QRect(0, 0, width, 0), test_only=True)

    def setGeometry(self, rect: QRect) -> None:
        super().setGeometry(rect)
        self._do_layout(rect, test_only=False)

    def sizeHint(self) -> QSize:
        return self.minimumSize()

    def minimumSize(self) -> QSize:
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        m = self.contentsMargins()
        size += QSize(m.left() + m.right(), m.top() + m.bottom())
        return size

    def _do_layout(self, rect: QRect, test_only: bool) -> int:
        m = self.contentsMargins()
        eff = rect.adjusted(m.left(), m.top(), -m.right(), -m.bottom())
        lines: list[list[tuple[Any, QSize]]] = []
        cur_line: list[tuple[Any, QSize]] = []
        cur_w = 0
        avail_w = max(140, eff.width())

        for item in self._items:
            sz = item.sizeHint()
            next_w = cur_w + (self._h_space if cur_line else 0) + sz.width()
            if cur_line and next_w > avail_w:
                lines.append(cur_line)
                cur_line = [(item, sz)]
                cur_w = sz.width()
            else:
                cur_line.append((item, sz))
                cur_w = next_w
        if cur_line:
            lines.append(cur_line)

        y = eff.top()
        for line in lines:
            line_h = max((sz.height() for _, sz in line), default=0)
            x_right = eff.right()
            for item, sz in line:
                x = x_right - sz.width()
                if not test_only:
                    item.setGeometry(QRect(QPoint(x, y), sz))
                x_right = x - self._h_space
            y += line_h + self._v_space
        return (y - self._v_space - rect.top()) + m.bottom()


class CinemaWordChip(QLabel):
    """Luminous ivory-gold Arabic word chip overlaid inside the Visual-Novel cinema dialogue bar."""

    hovered = Signal(object, dict)
    unhovered = Signal()
    clicked = Signal(dict)

    def __init__(self, word_data: dict[str, Any], parent: QWidget | None = None) -> None:
        super().__init__(str(word_data.get("ar", "")), parent)
        self.word_data = word_data
        self._spoken = False
        self._hovered = False
        self.setFont(QFont("Amiri", 22, QFont.Weight.Bold))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMouseTracking(True)
        self._apply_style()

    def set_spoken(self, spoken: bool) -> None:
        if self._spoken != spoken:
            self._spoken = spoken
            self._apply_style()

    def _apply_style(self) -> None:
        if self._spoken:
            self.setStyleSheet(
                "QLabel { background-color: rgba(245, 158, 11, 225); color: #0F172A; "
                "border: 2px solid #FEF08A; border-radius: 10px; padding: 1px 10px; }"
            )
        elif self._hovered:
            self.setStyleSheet(
                "QLabel { background-color: rgba(99, 102, 241, 215); color: #FFFFFF; "
                "border: 2px solid #C7D2FE; border-radius: 10px; padding: 1px 10px; }"
            )
        else:
            self.setStyleSheet(
                "QLabel { background-color: rgba(255, 255, 255, 18); color: #FEF9C3; "
                "border: 1px solid rgba(253, 230, 138, 55); border-radius: 10px; padding: 1px 10px; }"
            )

    def enterEvent(self, event) -> None:  # noqa: N802
        self._hovered = True
        self._apply_style()
        self.hovered.emit(self, self.word_data)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self._hovered = False
        self._apply_style()
        self.unhovered.emit()
        super().leaveEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.word_data)
            event.accept()
            return
        super().mousePressEvent(event)


class QuranStoriesView(QWidget):
    """Module 9: Visual-Novel Cinema for ALL 30 Complete 8-Scene Quranic Stories (240 Scenes)."""

    progress_changed = Signal()

    def __init__(self, store: TemplateStore, audio: OfflineAudioEngine, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"
        self._dark = True  # Cinema popover uses sleek dark velvet theme to match cinema stage!

        self._data: dict[str, Any] = self.store.get_quran_stories()
        self._stories: list[dict[str, Any]] = self._data.get("stories", [])
        self._filtered: list[dict[str, Any]] = list(self._stories)
        self._current: dict[str, Any] | None = self._stories[0] if self._stories else None
        self._scene_idx: int = 0
        self._show_narrator: bool = True

        self._word_chips: list[CinemaWordChip] = []
        self._scene_dots: list[QPushButton] = []

        # Floating Scholarly Popover (always sleek dark-gold over cinema!)
        self.word_popover = QuranWordHoverPopover()
        self.word_popover.set_dark_mode(True)
        self._hide_pop_timer = QTimer(self)
        self._hide_pop_timer.setSingleShot(True)
        self._hide_pop_timer.setInterval(95)
        self._hide_pop_timer.timeout.connect(self.word_popover.hide)

        # Synchronized Audio + Live Word-by-Word Highlighter + Auto-Movie Chaining
        self._hl_timer = QTimer(self)
        self._hl_timer.setInterval(40)
        self._hl_timer.timeout.connect(self._tick_highlighter)
        self._hl_word_idx: int = -1
        self._auto_movie: bool = False

        self._build_ui()
        self._populate_categories()
        self._refresh_story_list()
        if self._current:
            self.select_story(self._current["id"], close_drawer=True)

    # ------------------------------------------------------------------ Cinema UI Build
    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(14, 10, 14, 12)
        outer.setSpacing(0)

        # Layered Cinema Container (GridLayout stacks full-bleed Canvas + transparent HUD cleanly!)
        cinema_host = QWidget()
        grid = QGridLayout(cinema_host)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(0)

        # LAYER 0: Full-Bleed Animated Visual-Novel Canvas
        self.vn_canvas = QuranVisualNovelCanvas()
        grid.addWidget(self.vn_canvas, 0, 0)

        # LAYER 1: Transparent Cinema HUD Overlay
        hud = QWidget()
        hud.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        hud.setStyleSheet("background: transparent;")
        hud_lay = QVBoxLayout(hud)
        hud_lay.setContentsMargins(18, 14, 18, 10)
        hud_lay.setSpacing(8)

        # ==================== TOP FLOATING HUD: STORY SELECTOR + DISCOVERY TOASTS ====================
        top_hud = QHBoxLayout()
        top_hud.setAlignment(Qt.AlignmentFlag.AlignTop)
        top_hud.setSpacing(12)

        # Top-Left: Drawer button + Cinematic Story Title Plate
        tl_box = QVBoxLayout()
        tl_box.setSpacing(6)
        tl_btn_row = QHBoxLayout()
        tl_btn_row.setSpacing(8)

        self.btn_drawer = QPushButton("📚 Geschichten (30)")
        self.btn_drawer.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_drawer.setStyleSheet(
            "QPushButton { background: rgba(15, 23, 42, 215); color: #FEF08A; border: 1.5px solid rgba(253,230,138,140); "
            "border-radius: 12px; padding: 6px 14px; font-weight: 800; font-size: 12px; }"
            "QPushButton:hover { background: rgba(245, 158, 11, 220); color: #0F172A; }"
        )
        self.btn_drawer.clicked.connect(self._toggle_story_drawer)

        self.btn_codex = QPushButton("📖 Voller Text && Notizen")
        self.btn_codex.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_codex.setStyleSheet(
            "QPushButton { background: rgba(15, 23, 42, 200); color: #E2E8F0; border: 1px solid rgba(148,163,184,120); "
            "border-radius: 12px; padding: 6px 12px; font-weight: 700; font-size: 12px; }"
            "QPushButton:hover { background: rgba(79, 70, 229, 215); color: #FFFFFF; }"
        )
        self.btn_codex.clicked.connect(self._toggle_codex_drawer)

        self.lbl_prog_pill = QLabel("0 / 30 ✓")
        self.lbl_prog_pill.setFixedHeight(30)
        self.lbl_prog_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_prog_pill.setStyleSheet(
            "background: rgba(13, 148, 136, 215); color: #FFFFFF; border-radius: 10px; "
            "padding: 3px 11px; font-weight: 800; font-size: 11px;"
        )

        tl_btn_row.addWidget(self.btn_drawer)
        tl_btn_row.addWidget(self.btn_codex)
        tl_btn_row.addWidget(self.lbl_prog_pill)
        tl_btn_row.addStretch(1)
        tl_box.addLayout(tl_btn_row)

        # Translucent Story Title Plate (compact floating glass plate so the animated sky stays wide open!)
        title_plate = QFrame()
        title_plate.setMaximumWidth(560)
        title_plate.setStyleSheet(
            "QFrame { background: rgba(10, 14, 24, 182); border: 1px solid rgba(253, 230, 138, 95); border-radius: 14px; }"
        )
        tpl = QVBoxLayout(title_plate)
        tpl.setContentsMargins(14, 7, 16, 7)
        tpl.setSpacing(2)
        self.lbl_story_title = QLabel()
        self.lbl_story_title.setStyleSheet("color: #FEF9C3; font-size: 15px; font-weight: 800; background: transparent; border: none;")
        self.lbl_story_sub = QLabel()
        self.lbl_story_sub.setStyleSheet("color: #CBD5E1; font-size: 11px; font-weight: 600; background: transparent; border: none;")
        tpl.addWidget(self.lbl_story_title)
        tpl.addWidget(self.lbl_story_sub)
        tl_box.addWidget(title_plate)
        top_hud.addLayout(tl_box, 1)

        # Top-Right: Floating Visual-Novel Discovery Toasts (just like 'New item found' / 'New note' in reference image!)
        toast_panel = QFrame()
        toast_panel.setFixedWidth(320)
        toast_panel.setStyleSheet(
            "QFrame { background: rgba(15, 19, 30, 196); border: 1px solid rgba(253, 230, 138, 100); border-radius: 14px; }"
        )
        t_lay = QVBoxLayout(toast_panel)
        t_lay.setContentsMargins(12, 9, 12, 9)
        t_lay.setSpacing(6)

        self.lbl_toast_scene = QLabel()
        self.lbl_toast_scene.setWordWrap(True)
        self.lbl_toast_scene.setStyleSheet("color: #FDE68A; font-size: 12px; font-weight: 800; background: transparent; border: none;")

        self.lbl_toast_word = QLabel()
        self.lbl_toast_word.setWordWrap(True)
        self.lbl_toast_word.setStyleSheet("color: #E2E8F0; font-size: 11px; font-weight: 700; background: transparent; border: none;")

        self.lbl_toast_scholar = QLabel()
        self.lbl_toast_scholar.setWordWrap(True)
        self.lbl_toast_scholar.setStyleSheet("color: #99F6E4; font-size: 11px; font-weight: 600; background: transparent; border: none;")

        t_lay.addWidget(self.lbl_toast_scene)
        t_lay.addWidget(self.lbl_toast_word)
        t_lay.addWidget(self.lbl_toast_scholar)
        top_hud.addWidget(toast_panel, 0, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)

        hud_lay.addLayout(top_hud)

        # ==================== MIDDLE OPEN CINEMA VIEWPORT + SLIDE-OVER DRAWERS ====================
        mid_row = QHBoxLayout()
        mid_row.setSpacing(12)

        # Glassmorphic Left Drawer: All 30 Quranic Stories (toggled via '📚 Geschichten (30)')
        self.story_drawer = QFrame()
        self.story_drawer.setObjectName("VnStoryDrawer")
        self.story_drawer.setFixedWidth(360)
        self.story_drawer.setStyleSheet(
            "QFrame#VnStoryDrawer { background: rgba(11, 15, 26, 240); border: 1.5px solid rgba(253, 230, 138, 135); border-radius: 16px; }"
            "QLabel { color: #FEF9C3; background: transparent; border: none; }"
            "QComboBox, QLineEdit { background: rgba(30, 41, 59, 230); color: #F8FAFC; border: 1px solid #475569; border-radius: 10px; padding: 5px 9px; }"
            "QListWidget#VnStoryList { background: transparent; border: none; color: #F8FAFC; outline: none; }"
            "QListWidget#VnStoryList::item { color: #F1F5F9; background: rgba(30, 41, 59, 145); border: 1px solid rgba(71, 85, 105, 110); padding: 7px 9px; border-radius: 10px; margin: 3px 2px; }"
            "QListWidget#VnStoryList::item:selected { background: #F59E0B; color: #0F172A; border: 1px solid #FEF08A; font-weight: 800; }"
            "QListWidget#VnStoryList::item:hover { background: rgba(99, 102, 241, 175); color: #FFFFFF; }"
        )
        sd_lay = QVBoxLayout(self.story_drawer)
        sd_lay.setContentsMargins(12, 10, 12, 10)
        sd_lay.setSpacing(7)

        sd_hdr = QHBoxLayout()
        lbl_sd = QLabel("📚 Alle 30 Koran-Geschichten (Vollversion)")
        lbl_sd.setStyleSheet("font-weight: 800; font-size: 13px; color: #FDE68A;")
        btn_close_sd = QPushButton("✕")
        btn_close_sd.setFixedSize(26, 24)
        btn_close_sd.setStyleSheet("background: rgba(51,65,85,180); color: #F8FAFC; border: none; border-radius: 8px; font-weight: 800;")
        btn_close_sd.clicked.connect(lambda: self.story_drawer.setVisible(False))
        sd_hdr.addWidget(lbl_sd, 1)
        sd_hdr.addWidget(btn_close_sd)
        sd_lay.addLayout(sd_hdr)

        self.cmb_cat = QComboBox()
        self.cmb_cat.currentIndexChanged.connect(self._refresh_story_list)
        sd_lay.addWidget(self.cmb_cat)

        self.inp_search = QLineEdit()
        self.inp_search.setPlaceholderText("Prophet, Geschichte oder Sura suchen…")
        self.inp_search.textChanged.connect(self._refresh_story_list)
        sd_lay.addWidget(self.inp_search)

        self.lst_stories = QListWidget()
        self.lst_stories.setObjectName("VnStoryList")
        self.lst_stories.setWordWrap(True)
        self.lst_stories.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.lst_stories.itemClicked.connect(self._on_list_clicked)
        sd_lay.addWidget(self.lst_stories, 1)
        self.story_drawer.setVisible(False)
        mid_row.addWidget(self.story_drawer)

        mid_row.addStretch(1)

        # Glassmorphic Right Drawer: Complete 8-Scene Story Text & Scholarly Codex
        self.codex_drawer = QFrame()
        self.codex_drawer.setObjectName("VnCodexDrawer")
        self.codex_drawer.setFixedWidth(480)
        self.codex_drawer.setStyleSheet(
            "QFrame#VnCodexDrawer { background: rgba(11, 15, 26, 240); border: 1.5px solid rgba(129, 140, 248, 150); border-radius: 16px; }"
            "QLabel { color: #F1F5F9; background: transparent; border: none; }"
            "QScrollArea { background: transparent; border: none; }"
        )
        cd_lay = QVBoxLayout(self.codex_drawer)
        cd_lay.setContentsMargins(14, 10, 14, 10)
        cd_lay.setSpacing(6)
        cd_hdr = QHBoxLayout()
        self.lbl_codex_hdr = QLabel("📖 Komplette Geschichte (8 Szenen) & Lehre")
        self.lbl_codex_hdr.setWordWrap(True)
        self.lbl_codex_hdr.setStyleSheet("color: #A5B4FC; font-weight: 800; font-size: 13px;")
        btn_close_cd = QPushButton("✕")
        btn_close_cd.setFixedSize(26, 24)
        btn_close_cd.setStyleSheet("background: rgba(51,65,85,180); color: #F8FAFC; border: none; border-radius: 8px; font-weight: 800;")
        btn_close_cd.clicked.connect(lambda: self.codex_drawer.setVisible(False))
        cd_hdr.addWidget(self.lbl_codex_hdr, 1)
        cd_hdr.addWidget(btn_close_cd)
        cd_lay.addLayout(cd_hdr)

        self.codex_scroll = QScrollArea()
        self.codex_scroll.setWidgetResizable(True)
        self.codex_body = QWidget()
        self.codex_body.setStyleSheet("background: transparent;")
        self.codex_list_lay = QVBoxLayout(self.codex_body)
        self.codex_list_lay.setContentsMargins(0, 0, 4, 0)
        self.codex_list_lay.setSpacing(8)
        self.codex_scroll.setWidget(self.codex_body)
        cd_lay.addWidget(self.codex_scroll, 1)
        self.codex_drawer.setVisible(False)
        mid_row.addWidget(self.codex_drawer)

        hud_lay.addLayout(mid_row, 1)

        # ==================== BOTTOM VISUAL-NOVEL STORYTELLING DIALOGUE BAR ====================
        dlg_wrap = QVBoxLayout()
        dlg_wrap.setContentsMargins(84, 0, 24, 0)  # Leaves clean room for bottom-left Moon-Wreath Medallion!
        dlg_wrap.setSpacing(5)

        # Scene Caption + Live Scholar Hint micro-row
        sc_meta_row = QHBoxLayout()
        sc_meta_row.setSpacing(10)
        self.lbl_scene_pill = QLabel("Szene 1 / 8")
        self.lbl_scene_pill.setStyleSheet(
            "background: rgba(245, 158, 11, 215); color: #0F172A; border-radius: 9px; "
            "padding: 2px 10px; font-size: 11px; font-weight: 800;"
        )
        self.lbl_hover_hint = QLabel("✨ Maus über jedes arabische Wort → Bedeutung + Ibn ʿAqīl · al-Chalīl · as-Suyūṭī Analyse")
        self.lbl_hover_hint.setStyleSheet("color: #CBD5E1; font-size: 11px; font-weight: 600;")
        sc_meta_row.addWidget(self.lbl_scene_pill)
        sc_meta_row.addWidget(self.lbl_hover_hint, 1)
        dlg_wrap.addLayout(sc_meta_row)

        # Interactive RTL Arabic Word Flow (Highlighter + Mouse-Hover Scholarly Popover!)
        self.word_flow_host = QWidget()
        self.word_flow_host.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.word_flow = RTLFlowLayout(self.word_flow_host, margin=2, h_spacing=7, v_spacing=5)
        dlg_wrap.addWidget(self.word_flow_host)

        # German Narration + Transliteration (crisp cinematic typography)
        self.lbl_scene_de = QLabel()
        self.lbl_scene_de.setWordWrap(True)
        self.lbl_scene_de.setStyleSheet("color: #F8FAFC; font-size: 15px; font-weight: 600; line-height: 1.35;")
        dlg_wrap.addWidget(self.lbl_scene_de)

        self.lbl_scene_lat = QLabel()
        self.lbl_scene_lat.setWordWrap(True)
        self.lbl_scene_lat.setStyleSheet("color: #94A3B8; font-size: 12px; font-style: italic;")
        dlg_wrap.addWidget(self.lbl_scene_lat)

        # Subtle Live Scholarly One-Liner Bar (always shows hovered/spoken word even when mouse moves!)
        self.lbl_scholar_strip = QLabel()
        self.lbl_scholar_strip.setWordWrap(True)
        self.lbl_scholar_strip.setStyleSheet("color: #A5B4FC; font-size: 11px; font-weight: 600;")
        dlg_wrap.addWidget(self.lbl_scholar_strip)

        hud_lay.addLayout(dlg_wrap)

        # Clean breathing space for centered golden filigree diamond line drawn on canvas
        hud_lay.addSpacing(22)

        # ==================== BOTTOM CENTER CINEMA 'MENU' CONTROLS ====================
        menu_bar = QHBoxLayout()
        menu_bar.setSpacing(7)

        def _vn_btn(txt: str, accent: bool = False) -> QPushButton:
            b = QPushButton(txt)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            if accent:
                b.setStyleSheet(
                    "QPushButton { background: rgba(245, 158, 11, 230); color: #0F172A; border: 1px solid #FEF08A; "
                    "border-radius: 10px; padding: 5px 13px; font-weight: 800; font-size: 12px; }"
                    "QPushButton:hover { background: #FDE047; }"
                )
            else:
                b.setStyleSheet(
                    "QPushButton { background: rgba(15, 23, 42, 195); color: #E2E8F0; border: 1px solid rgba(148,163,184,95); "
                    "border-radius: 10px; padding: 5px 10px; font-weight: 700; font-size: 11px; }"
                    "QPushButton:hover { background: rgba(99, 102, 241, 200); color: #FFFFFF; }"
                )
            return b

        self.btn_prev_scene = _vn_btn("◀ Szene")
        self.btn_prev_scene.clicked.connect(lambda: self.step_scene(-1))

        self.btn_auto_movie = _vn_btn("▶ Auto-Film (Audio + Animation)", accent=True)
        self.btn_auto_movie.clicked.connect(self.play_auto_movie)

        self.btn_play_scene = _vn_btn("🔊 Szene hören")
        self.btn_play_scene.clicked.connect(lambda: self.play_current_scene(auto_movie=False))

        self.btn_stop = _vn_btn("⏹ Stopp")
        self.btn_stop.clicked.connect(self.stop_narration)

        self.btn_next_scene = _vn_btn("Szene ▶")
        self.btn_next_scene.clicked.connect(lambda: self.step_scene(1))

        # Scene 1..8 progress dots
        self.dots_row = QHBoxLayout()
        self.dots_row.setSpacing(4)

        self.btn_narrator = _vn_btn("👤 Erzähler")
        self.btn_narrator.clicked.connect(self._toggle_narrator)

        self.btn_next_story = _vn_btn("Nächste Geschichte ⏭")
        self.btn_next_story.clicked.connect(lambda: self._step_story(1))

        self.btn_mark_read = _vn_btn("○ Gelernt")
        self.btn_mark_read.clicked.connect(self._toggle_mark_read)

        menu_bar.addStretch(1)
        menu_bar.addWidget(self.btn_prev_scene)
        menu_bar.addWidget(self.btn_auto_movie)
        menu_bar.addWidget(self.btn_play_scene)
        menu_bar.addWidget(self.btn_stop)
        menu_bar.addWidget(self.btn_next_scene)
        menu_bar.addSpacing(8)
        menu_bar.addLayout(self.dots_row)
        menu_bar.addSpacing(8)
        menu_bar.addWidget(self.btn_narrator)
        menu_bar.addWidget(self.btn_next_story)
        menu_bar.addWidget(self.btn_mark_read)
        menu_bar.addStretch(1)
        hud_lay.addLayout(menu_bar)

        grid.addWidget(hud, 0, 0)
        outer.addWidget(cinema_host, 1)

    # ------------------------------------------------------------------ Lifecycle & Language
    def set_dark_mode(self, _dark: bool) -> None:
        # Cinema stage is always atmospheric midnight-velvet; keep popover dark-gold for seamless contrast!
        self.word_popover.set_dark_mode(True)

    def set_language(self, lang: str) -> None:
        self.lang = lang
        is_ar = lang == "ar"
        self.btn_drawer.setText("📚 القِصَصُ (٣٠)" if is_ar else "📚 Geschichten (30)")
        self.btn_codex.setText("📖 القِصَّةُ كَامِلَةً" if is_ar else "📖 Voller Text && Notizen")
        self.btn_auto_movie.setText("▶ عَرْضٌ تِلْقَائِيّ (صوت + رسوم)" if is_ar else "▶ Auto-Film (Audio + Animation)")
        self.btn_play_scene.setText("🔊 المَشْهَد" if is_ar else "🔊 Szene hören")
        self.btn_stop.setText("⏹ إيقاف" if is_ar else "⏹ Stopp")
        self.btn_prev_scene.setText("السابق ▶" if is_ar else "◀ Szene")
        self.btn_next_scene.setText("◀ التالي" if is_ar else "Szene ▶")
        self.btn_narrator.setText("👤 الرَّاوِي" if is_ar else "👤 Erzähler")
        self.btn_next_story.setText("القصة التالية ⏭" if is_ar else "Nächste Geschichte ⏭")
        self._populate_categories()
        self._refresh_story_list()
        if self._current:
            self._render_current_scene()

    def hideEvent(self, event) -> None:  # noqa: N802
        try:
            if self.word_popover is not None:
                self.word_popover.hide()
            self.stop_narration()
        except RuntimeError:
            pass
        super().hideEvent(event)

    def refresh(self) -> None:
        self._data = self.store.get_quran_stories()
        self._stories = self._data.get("stories", [])
        self._refresh_story_list()
        if self._current:
            self.select_story(self._current["id"], close_drawer=False)

    # ------------------------------------------------------------------ Drawers & Story Selection
    def _toggle_story_drawer(self) -> None:
        want = not self.story_drawer.isVisible()
        self.story_drawer.setVisible(want)
        if want:
            self.codex_drawer.setVisible(False)

    def _toggle_codex_drawer(self) -> None:
        want = not self.codex_drawer.isVisible()
        if want:
            self._populate_codex()
            self.story_drawer.setVisible(False)
        self.codex_drawer.setVisible(want)

    def _toggle_narrator(self) -> None:
        self._show_narrator = not self._show_narrator
        self.vn_canvas.set_show_narrator(self._show_narrator)

    def _completed_set(self) -> set[str]:
        return set(self.store.get_progress().get("completed_quran_stories", []))

    def _populate_categories(self) -> None:
        self.cmb_cat.blockSignals(True)
        self.cmb_cat.clear()
        is_ar = self.lang == "ar"
        self.cmb_cat.addItem("جميع القصص (٣٠ قصة كاملة)" if is_ar else "Alle 30 Koran-Geschichten (Vollversion)", "")
        seen: set[str] = set()
        for st in self._stories:
            key = st["category_de"]
            if key not in seen:
                seen.add(key)
                self.cmb_cat.addItem(st["category_ar"] if is_ar else key, key)
        self.cmb_cat.blockSignals(False)

    def _refresh_story_list(self) -> None:
        q = self.inp_search.text().strip().lower()
        cat = self.cmb_cat.currentData() or ""
        done = self._completed_set()
        self.lbl_prog_pill.setText(f"{len(done)} / {len(self._stories)} ✓")

        self._filtered = []
        self.lst_stories.clear()
        is_ar = self.lang == "ar"
        for st in self._stories:
            if cat and st["category_de"] != cat:
                continue
            if q:
                hay = f"{st['title_de']} {st['title_ar']} {st['surah_ref']} {st['category_de']}".lower()
                if q not in hay:
                    continue
            self._filtered.append(st)
            mark = "✓" if st["id"] in done else "○"
            label = (
                f"{mark} #{st['number']:02d} · {st['title_ar']}\n    {st['surah_ref']} (٨ مشاهد)"
                if is_ar
                else f"{mark} #{st['number']:02d} · {st['title_de']}\n    {st['title_ar']} · 8 Szenen"
            )
            it = QListWidgetItem(label)
            it.setData(Qt.ItemDataRole.UserRole, st["id"])
            it.setForeground(QColor("#F1F5F9"))
            self.lst_stories.addItem(it)
            if self._current and st["id"] == self._current["id"]:
                self.lst_stories.setCurrentItem(it)

    def _on_list_clicked(self, item: QListWidgetItem) -> None:
        sid = item.data(Qt.ItemDataRole.UserRole)
        if sid:
            self.select_story(sid, close_drawer=True)

    def _step_story(self, delta: int) -> None:
        if not self._filtered or not self._current:
            return
        ids = [s["id"] for s in self._filtered]
        idx = ids.index(self._current["id"]) if self._current["id"] in ids else 0
        self.select_story(ids[(idx + delta) % len(ids)], close_drawer=True)

    def select_story(self, story_id: str, *, close_drawer: bool = True) -> None:
        self.stop_narration()
        self.word_popover.hide()
        found = next((s for s in self._stories if s["id"] == story_id), None)
        if not found:
            return
        self._current = found
        self._scene_idx = 0
        if close_drawer:
            self.story_drawer.setVisible(False)
            self.codex_drawer.setVisible(False)
        self._rebuild_scene_dots()
        self._render_current_scene()
        self._update_read_button()
        for i in range(self.lst_stories.count()):
            it = self.lst_stories.item(i)
            if it.data(Qt.ItemDataRole.UserRole) == story_id:
                self.lst_stories.setCurrentRow(i)
                break

    def step_scene(self, delta: int) -> None:
        if not self._current:
            return
        scenes = self._current.get("scenes", [])
        if not scenes:
            return
        self.stop_narration()
        self._scene_idx = (self._scene_idx + delta) % len(scenes)
        self._render_current_scene()

    def jump_to_scene(self, idx: int, *, auto_play: bool = False) -> None:
        if not self._current:
            return
        scenes = self._current.get("scenes", [])
        if 0 <= idx < len(scenes):
            self.stop_narration()
            self._scene_idx = idx
            self._render_current_scene()
            if auto_play:
                self.play_current_scene(auto_movie=False)

    # ------------------------------------------------------------------ Scene Rendering
    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def _rebuild_scene_dots(self) -> None:
        self._clear_layout(self.dots_row)
        self._scene_dots = []
        scenes = (self._current or {}).get("scenes", [])
        for i in range(len(scenes)):
            b = QPushButton(str(i + 1))
            b.setFixedSize(24, 24)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, idx=i: self.jump_to_scene(idx, auto_play=True))
            self.dots_row.addWidget(b)
            self._scene_dots.append(b)

    def _update_dots_style(self) -> None:
        for i, b in enumerate(self._scene_dots):
            if i == self._scene_idx:
                b.setStyleSheet(
                    "background: #F59E0B; color: #0F172A; border: 1.5px solid #FEF08A; border-radius: 12px; font-weight: 800; font-size: 11px;"
                )
            elif i < self._scene_idx:
                b.setStyleSheet(
                    "background: rgba(13, 148, 136, 180); color: #FFFFFF; border: none; border-radius: 12px; font-weight: 700; font-size: 10px;"
                )
            else:
                b.setStyleSheet(
                    "background: rgba(30, 41, 59, 185); color: #CBD5E1; border: 1px solid #475569; border-radius: 12px; font-weight: 600; font-size: 10px;"
                )

    def _render_current_scene(self) -> None:
        st = self._current
        if not st:
            return
        scenes = st.get("scenes", [])
        if not scenes:
            return
        self._scene_idx = max(0, min(self._scene_idx, len(scenes) - 1))
        sc = scenes[self._scene_idx]

        # Update Animated Visual-Novel Backdrop!
        self.vn_canvas.set_scene(
            sc.get("backdrop", "garden_palace"),
            sc.get("ambient_fx", "sunbeams"),
            self._scene_idx,
            len(scenes),
        )

        # Top-Left Title Plate
        self.lbl_story_title.setText(
            f"#{st['number']:02d} · {st['title_ar']}" if self.lang == "ar" else f"#{st['number']:02d} · {st['title_de']}"
        )
        self.lbl_story_sub.setText(f"{st['title_ar']}  ·  {st['surah_ref']}")

        # Top-Right Visual-Novel Discovery Toasts!
        self.lbl_toast_scene.setText(f"📜 Neue Notiz · {sc.get('panel_caption_de', '')}")
        self.lbl_toast_word.setText(
            f"✨ Schlüsselwort: {sc.get('discovery_word', '')}  (Wurzel {sc.get('discovery_root', '—')})"
        )
        self.lbl_toast_scholar.setText(f"🏛 Quelle: {sc.get('discovery_scholar', 'Ibn ʿAqīl · as-Suyūṭī')}")

        # Bottom Cinema Dialogue Box
        self.lbl_scene_pill.setText(f"Szene {self._scene_idx + 1} / {len(scenes)} · {sc.get('panel_caption_de', '')}")
        self.lbl_scene_de.setText(sc.get("de", ""))
        self.lbl_scene_lat.setText(sc.get("latin", ""))

        # Rebuild Interactive RTL Arabic Word Chips!
        self._clear_layout(self.word_flow)
        self._word_chips = []
        for wd in sc.get("words", []):
            chip = CinemaWordChip(wd)
            chip.hovered.connect(self._on_word_hovered)
            chip.unhovered.connect(self._on_word_unhovered)
            chip.clicked.connect(self._on_word_clicked)
            self.word_flow.addWidget(chip)
            self._word_chips.append(chip)

        avail_w = max(720, self.width() - 160)
        flow_h = max(46, self.word_flow.heightForWidth(avail_w) + 6)
        self.word_flow_host.setMinimumHeight(flow_h)
        self.word_flow_host.updateGeometry()

        if sc.get("words"):
            self._update_scholar_strip(sc["words"][0])
        self._update_dots_style()

    def _populate_codex(self) -> None:
        self._clear_layout(self.codex_list_lay)
        st = self._current
        if not st:
            return
        self.lbl_codex_hdr.setText(f"📖 #{st['number']:02d} {st['title_de']} (Alle 8 Szenen)")
        total_h = 20
        for i, sc in enumerate(st.get("scenes", [])):
            card = QFrame()
            card.setStyleSheet(
                "QFrame { background: rgba(30, 41, 59, 185); border: 1px solid #475569; border-radius: 12px; }"
            )
            cl = QVBoxLayout(card)
            cl.setContentsMargins(10, 8, 10, 8)
            cl.setSpacing(3)
            cap_txt = str(sc.get("panel_caption_de", "")).replace("&", "&&")
            btn_j = QPushButton(f"▶ {cap_txt}")
            btn_j.setStyleSheet(
                "QPushButton { background: transparent; color: #FDE68A; border: none; text-align: left; font-weight: 800; font-size: 12px; }"
                "QPushButton:hover { color: #FFFFFF; }"
            )
            btn_j.clicked.connect(lambda _=False, idx=i: self._jump_from_codex(idx))
            ar_l = QLabel(sc["ar"])
            ar_l.setFont(QFont("Amiri", 16, QFont.Weight.Bold))
            ar_l.setAlignment(Qt.AlignmentFlag.AlignRight)
            ar_l.setWordWrap(True)
            de_l = QLabel(sc["de"])
            de_l.setWordWrap(True)
            de_l.setStyleSheet("color: #CBD5E1; font-size: 12px;")
            cl.addWidget(btn_j)
            cl.addWidget(ar_l)
            cl.addWidget(de_l)
            card.setMinimumHeight(112)
            total_h += 120
            self.codex_list_lay.addWidget(card)

        # Moral at bottom of Codex
        m_card = QFrame()
        m_card.setStyleSheet("QFrame { background: rgba(13, 148, 136, 70); border: 1px solid #14B8A6; border-radius: 12px; }")
        ml = QVBoxLayout(m_card)
        ml.setContentsMargins(10, 8, 10, 8)
        m1 = QLabel(f"★ Lehre: {st.get('moral_ar', '')}")
        m1.setFont(QFont("Amiri", 15, QFont.Weight.Bold))
        m1.setWordWrap(True)
        m2 = QLabel(st.get("moral_de", ""))
        m2.setWordWrap(True)
        m2.setStyleSheet("color: #CCFBF1; font-size: 12px; font-weight: 700;")
        ml.addWidget(m1)
        ml.addWidget(m2)
        m_card.setMinimumHeight(92)
        total_h += 110
        self.codex_list_lay.addWidget(m_card)
        self.codex_list_lay.addStretch(1)
        self.codex_body.setMinimumHeight(total_h)
        self.codex_body.updateGeometry()

    def _jump_from_codex(self, idx: int) -> None:
        self.codex_drawer.setVisible(False)
        self.jump_to_scene(idx, auto_play=True)

    # ------------------------------------------------------------------ Scholarly Word Hover & Click
    def _on_word_hovered(self, widget: CinemaWordChip, word_data: dict[str, Any]) -> None:
        self._hide_pop_timer.stop()
        self.word_popover.show_for_word(widget, word_data, dark=True)
        self._update_scholar_strip(word_data)

    def _on_word_unhovered(self) -> None:
        self._hide_pop_timer.start()

    def _on_word_clicked(self, word_data: dict[str, Any]) -> None:
        self._update_scholar_strip(word_data)
        ar = str(word_data.get("ar", "")).strip()
        if ar and ar != "ﷺ":
            sentence = self._current["scenes"][self._scene_idx]["ar"] if self._current else ""
            chip = self.sender()
            index = self._word_chips.index(chip) if chip in self._word_chips else -1
            self.stop_narration()
            self.audio.play_word(ar, sentence=sentence, index=index)

    def _update_scholar_strip(self, wd: dict[str, Any]) -> None:
        self.lbl_scholar_strip.setText(
            f"🏛 {wd.get('ar', '')} = {wd.get('de', '')} (Wurzel {wd.get('root', '—')})  ·  "
            f"📘 {wd.get('syntax_source', 'Ibn ʿAqīl')}  ·  📗 {wd.get('semantic_source', 'al-Chalīl / as-Suyūṭī')}"
        )

    # ------------------------------------------------------------------ Audio + Live Word Highlighter + Auto-Movie
    def play_auto_movie(self) -> None:
        """Start full animated Visual-Novel playback from current scene through Scene 8 with live highlighter!"""
        self.play_current_scene(auto_movie=True)

    def play_current_scene(self, *, auto_movie: bool = False) -> None:
        st = self._current
        if not st:
            return
        scenes = st.get("scenes", [])
        if not (0 <= self._scene_idx < len(scenes)):
            return
        self.stop_narration()
        self._auto_movie = auto_movie
        self._hl_word_idx = -1
        sc = scenes[self._scene_idx]

        self.vn_canvas.set_speaking(True)
        self.audio.play_arabic(sc["ar"])
        self._tick_highlighter()
        self._hl_timer.start()

    def _tick_highlighter(self) -> None:
        """Mark the word that is being spoken right now; move on only when the voice has finished."""
        if self.audio.is_speaking():
            entry = self.audio.current_timing(self._current["scenes"][self._scene_idx]["ar"]) if self._current else None
            idx = Timings.word_at(entry, self.audio.position_ms()) if entry else -1
            if idx != self._hl_word_idx:
                self._hl_word_idx = idx
                for i, chip in enumerate(self._word_chips):
                    chip.set_spoken(i == idx)
                if 0 <= idx < len(self._word_chips):
                    self._update_scholar_strip(self._word_chips[idx].word_data)
            return

        # Finished current scene!
        self._hl_timer.stop()
        self.vn_canvas.set_speaking(False)
        for chip in self._word_chips:
            chip.set_spoken(False)
        if self._auto_movie and self._current and (self._scene_idx + 1) < len(self._current.get("scenes", [])):
            QTimer.singleShot(520, self._advance_auto_movie)

    def _advance_auto_movie(self) -> None:
        if not self._auto_movie or not self._current:
            return
        if self._scene_idx + 1 < len(self._current.get("scenes", [])):
            self._scene_idx += 1
            self._render_current_scene()
            self.play_current_scene(auto_movie=True)

    def stop_narration(self) -> None:
        self._hl_timer.stop()
        self.audio.stop_speaking()
        self._auto_movie = False
        self.vn_canvas.set_speaking(False)
        for chip in self._word_chips:
            chip.set_spoken(False)

    # ------------------------------------------------------------------ Progress
    def _toggle_mark_read(self) -> None:
        if not self._current:
            return
        prog = self.store.get_progress()
        done = set(prog.get("completed_quran_stories", []))
        sid = self._current["id"]
        if sid in done:
            done.remove(sid)
        else:
            done.add(sid)
        self.store.save_progress(
            ProgressUpdateRequest(
                mastered_letters=prog.get("mastered_letters", []),
                mastered_words=prog.get("mastered_words", []),
                quiz_correct=prog.get("quiz_correct", 0),
                quiz_total=prog.get("quiz_total", 0),
                completed_quran_stories=sorted(done),
            )
        )
        self._update_read_button()
        self._refresh_story_list()
        self.progress_changed.emit()

    def _update_read_button(self) -> None:
        if not self._current:
            return
        is_done = self._current["id"] in self._completed_set()
        if self.lang == "ar":
            self.btn_mark_read.setText("✓ تمّت القراءة" if is_done else "○ تحديد كمقروءة")
        else:
            self.btn_mark_read.setText("✓ Gelernt" if is_done else "○ Gelernt")
        if is_done:
            self.btn_mark_read.setStyleSheet(
                "QPushButton { background: rgba(13, 148, 136, 225); color: #FFFFFF; border: 1px solid #5EEAD4; "
                "border-radius: 10px; padding: 5px 10px; font-weight: 800; font-size: 11px; }"
            )
        else:
            self.btn_mark_read.setStyleSheet(
                "QPushButton { background: rgba(15, 23, 42, 195); color: #E2E8F0; border: 1px solid rgba(148,163,184,95); "
                "border-radius: 10px; padding: 5px 10px; font-weight: 700; font-size: 11px; }"
            )
