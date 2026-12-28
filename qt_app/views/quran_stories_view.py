"""
Tab 9: Quranic Stories (قِصَصُ القُرْآنِ الكَرِيمِ) — Bayan v11.0.0.

Features:
- 25 complete Quranic stories told in simple, clear Arabic + German narration (4 comic scenes each)
- Animated 4-panel respectful Islamic Comic Stage (QuranComicStageWidget) synced to narration
- 100 % local human neural audio narration (ar-SA-HamedNeural) with LIVE word-by-word Highlighter
- Live Mouse-Hover tracking on EVERY Arabic word showing an instant floating Scholarly Popover
  (QuranWordHoverPopover) + docked inspector with:
    * German meaning & Arabic root (الجذر)
    * Syntactic analysis (Naḥw / Iʿrāb) citing Ibn ʿAqīl, Sībawaih, Ibn Hischām
    * Semantic & lexical analysis (Dilāla / Balāgha) citing al-Chalīl ibn Aḥmad, as-Suyūṭī,
      ar-Rāghib al-Iṣfahānī, al-Dschurdschānī & Ibn Manẓūr
"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QPoint, QRect, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QFont, QMouseEvent
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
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

from app.models import ProgressUpdateRequest
from app.template_store import TemplateStore
from qt_app.audio_engine import OfflineAudioEngine
from qt_app.quran_comic_stage import QuranComicStageWidget
from qt_app.quran_word_popover import QuranWordHoverPopover


class RTLFlowLayout(QLayout):
    """Right-to-left wrapping FlowLayout so vocalized Arabic words read naturally right-to-left."""

    def __init__(self, parent: QWidget | None = None, margin: int = 2, h_spacing: int = 6, v_spacing: int = 6) -> None:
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
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def takeAt(self, index: int):
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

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
        # Group items into lines first, then lay each line RIGHT-TO-LEFT!
        lines: list[list[tuple[Any, QSize]]] = []
        cur_line: list[tuple[Any, QSize]] = []
        cur_w = 0
        avail_w = max(120, eff.width())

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


class HoverableQuranWord(QLabel):
    """Interactive Arabic word chip with live audio-highlight & mouse-hover scholarly tracking."""

    hovered = Signal(object, dict)   # (word_widget, word_data)
    unhovered = Signal()
    clicked = Signal(dict)           # word_data

    def __init__(self, word_data: dict[str, Any], *, dark: bool = False, parent: QWidget | None = None) -> None:
        super().__init__(str(word_data.get("ar", "")), parent)
        self.word_data = word_data
        self._dark = dark
        self._spoken = False
        self._hovered = False
        self.setFont(QFont("Amiri", 21, QFont.Weight.Bold))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMouseTracking(True)
        self._apply_style()

    def set_dark_mode(self, dark: bool) -> None:
        self._dark = dark
        self._apply_style()

    def set_spoken(self, spoken: bool) -> None:
        if self._spoken != spoken:
            self._spoken = spoken
            self._apply_style()

    def _apply_style(self) -> None:
        if self._spoken:
            # Active Audio Highlighter glow (Amber/Gold)
            self.setStyleSheet(
                "QLabel { background-color: #FEF3C7; color: #92400E; "
                "border: 2px solid #F59E0B; border-radius: 10px; padding: 2px 9px; }"
            )
        elif self._hovered:
            # Active Mouse-Hover Highlighter glow (Indigo/Teal)
            if self._dark:
                self.setStyleSheet(
                    "QLabel { background-color: #1E1F3B; color: #FDE68A; "
                    "border: 2px solid #818CF8; border-radius: 10px; padding: 2px 9px; }"
                )
            else:
                self.setStyleSheet(
                    "QLabel { background-color: #EEF2FF; color: #3730A3; "
                    "border: 2px solid #4F46E5; border-radius: 10px; padding: 2px 9px; }"
                )
        else:
            if self._dark:
                self.setStyleSheet(
                    "QLabel { background-color: rgba(30,41,59,0.55); color: #F1F5F9; "
                    "border: 1px solid #334155; border-radius: 10px; padding: 2px 9px; }"
                )
            else:
                self.setStyleSheet(
                    "QLabel { background-color: #FAF9F6; color: #0F172A; "
                    "border: 1px solid #E7E5E4; border-radius: 10px; padding: 2px 9px; }"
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
    """Module 9: All 25 Quranic Stories with Comics, Audio, Live Word Highlighter & Scholarly Hover Analysis."""

    progress_changed = Signal()

    def __init__(self, store: TemplateStore, audio: OfflineAudioEngine, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"
        self._dark = False

        self._data: dict[str, Any] = self.store.get_quran_stories()
        self._stories: list[dict[str, Any]] = self._data.get("stories", [])
        self._filtered: list[dict[str, Any]] = list(self._stories)
        self._current: dict[str, Any] | None = self._stories[0] if self._stories else None
        self._active_scene_idx: int = 0
        self._show_latin: bool = True
        self._show_de: bool = True

        # Interactive word chips grouped by scene_idx for synchronized audio highlighting
        self._scene_frames: list[QFrame] = []
        self._scene_word_widgets: list[list[HoverableQuranWord]] = []

        # Floating Scholarly Word Popover
        self.word_popover = QuranWordHoverPopover()
        self._hide_pop_timer = QTimer(self)
        self._hide_pop_timer.setSingleShot(True)
        self._hide_pop_timer.setInterval(95)
        self._hide_pop_timer.timeout.connect(self.word_popover.hide)

        # Synchronized Audio + Live Word Highlighter timers
        self._hl_timer = QTimer(self)
        self._hl_timer.setInterval(440)
        self._hl_timer.timeout.connect(self._tick_word_highlighter)
        self._hl_scene_idx: int = 0
        self._hl_word_idx: int = -1
        self._hl_auto_chain: bool = False

        self._build_ui()
        self._populate_categories()
        self._refresh_list()
        if self._current:
            self.select_story(self._current["id"])

    # ------------------------------------------------------------------ UI Build
    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(14)

        # ==================== LEFT SIDEBAR (25 STORIES) ====================
        sidebar = QFrame()
        sidebar.setProperty("class", "card")
        sidebar.setFixedWidth(318)
        sb = QVBoxLayout(sidebar)
        sb.setContentsMargins(12, 12, 12, 12)
        sb.setSpacing(8)

        sb_hdr = QHBoxLayout()
        self.lbl_sb_title = QLabel("Koran-Geschichten (25)")
        self.lbl_sb_title.setProperty("class", "h3")
        self.lbl_sb_prog = QLabel("0 / 25 ✓")
        self.lbl_sb_prog.setProperty("class", "badgeTeal")
        sb_hdr.addWidget(self.lbl_sb_title)
        sb_hdr.addStretch(1)
        sb_hdr.addWidget(self.lbl_sb_prog)
        sb.addLayout(sb_hdr)

        self.cmb_cat = QComboBox()
        self.cmb_cat.currentIndexChanged.connect(self._refresh_list)
        sb.addWidget(self.cmb_cat)

        self.inp_search = QLineEdit()
        self.inp_search.setPlaceholderText("Prophet, Geschichte oder Sura suchen…")
        self.inp_search.textChanged.connect(self._refresh_list)
        sb.addWidget(self.inp_search)

        self.lst_stories = QListWidget()
        self.lst_stories.itemClicked.connect(self._on_list_clicked)
        sb.addWidget(self.lst_stories, 1)
        root.addWidget(sidebar)

        # ==================== RIGHT STAGE ====================
        right = QVBoxLayout()
        right.setSpacing(10)

        # Header Bar
        top_row = QHBoxLayout()
        top_row.setSpacing(8)
        self.lbl_story_badge = QLabel("#01 · Sura al-Baqara")
        self.lbl_story_badge.setProperty("class", "badgeCedar")
        self.lbl_story_title = QLabel()
        self.lbl_story_title.setProperty("class", "h2")
        self.btn_mark_read = QPushButton("✓ Als gelernt markieren")
        self.btn_mark_read.setProperty("class", "secondaryBtn")
        self.btn_mark_read.clicked.connect(self._toggle_mark_read)
        self.btn_prev = QPushButton("← Zurück")
        self.btn_prev.setProperty("class", "secondaryBtn")
        self.btn_prev.clicked.connect(lambda: self._step_story(-1))
        self.btn_next = QPushButton("Weiter →")
        self.btn_next.setProperty("class", "secondaryBtn")
        self.btn_next.clicked.connect(lambda: self._step_story(1))

        top_row.addWidget(self.lbl_story_badge)
        top_row.addWidget(self.lbl_story_title, 1)
        top_row.addWidget(self.btn_mark_read)
        top_row.addWidget(self.btn_prev)
        top_row.addWidget(self.btn_next)
        right.addLayout(top_row)

        # 4-Panel Illustrated Comic Stage
        self.comic_stage = QuranComicStageWidget()
        self.comic_stage.panel_clicked.connect(self._on_comic_panel_clicked)
        right.addWidget(self.comic_stage)

        # Audio & Live-Highlighter Controls
        ctrl = QFrame()
        ctrl.setProperty("class", "card")
        cl = QHBoxLayout(ctrl)
        cl.setContentsMargins(12, 8, 12, 8)
        cl.setSpacing(8)

        self.btn_play_all = QPushButton("▶ Ganze Geschichte (Audio + Highlighter)")
        self.btn_play_all.setProperty("class", "primaryBtn")
        self.btn_play_all.clicked.connect(self.play_full_story)

        self.btn_play_scene = QPushButton("🔊 Aktuelle Szene")
        self.btn_play_scene.setProperty("class", "indigoBtn")
        self.btn_play_scene.clicked.connect(lambda: self.play_scene(self._active_scene_idx, auto_chain=False))

        self.btn_stop = QPushButton("⏹ Stopp")
        self.btn_stop.setProperty("class", "secondaryBtn")
        self.btn_stop.clicked.connect(self.stop_narration)

        self.btn_play_moral = QPushButton("★ Lehre hören")
        self.btn_play_moral.setProperty("class", "tealBtn")
        self.btn_play_moral.clicked.connect(self._play_moral)

        self.chk_latin = QCheckBox("Umschrift")
        self.chk_latin.setChecked(True)
        self.chk_latin.toggled.connect(self._on_display_toggle)

        self.chk_de = QCheckBox("Deutsch")
        self.chk_de.setChecked(True)
        self.chk_de.toggled.connect(self._on_display_toggle)

        cl.addWidget(self.btn_play_all)
        cl.addWidget(self.btn_play_scene)
        cl.addWidget(self.btn_stop)
        cl.addWidget(self.btn_play_moral)
        cl.addStretch(1)
        cl.addWidget(self.chk_latin)
        cl.addWidget(self.chk_de)
        right.addWidget(ctrl)

        # Scrollable Story Text Area (4 Interactive Word-Flow Comic Scenes + Moral)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll_body = QWidget()
        self.scroll_lay = QVBoxLayout(self.scroll_body)
        self.scroll_lay.setContentsMargins(2, 2, 6, 8)
        self.scroll_lay.setSpacing(10)
        self.scroll.setWidget(self.scroll_body)
        right.addWidget(self.scroll, 1)

        # Docked Live Scholarly Inspector Strip (always shows hovered/clicked word's Ibn ʿAqīl + al-Chalīl / as-Suyūṭī analysis!)
        self.inspector_card = QFrame()
        self.inspector_card.setProperty("class", "editBox")
        il = QVBoxLayout(self.inspector_card)
        il.setContentsMargins(14, 9, 14, 9)
        il.setSpacing(4)

        in_top = QHBoxLayout()
        in_top.setSpacing(10)
        self.lbl_ins_word = QLabel("✨ Fahre mit der Maus über ein arabisches Wort")
        self.lbl_ins_word.setStyleSheet("font-size: 14px; font-weight: 800; background: transparent;")
        self.lbl_ins_meta = QLabel("Syntaktisch (Ibn ʿAqīl · Sībawaih · Ibn Hischām) & Semantisch (al-Chalīl · as-Suyūṭī · ar-Rāghib)")
        self.lbl_ins_meta.setProperty("class", "badgeIndigo")
        in_top.addWidget(self.lbl_ins_word, 1)
        in_top.addWidget(self.lbl_ins_meta)
        il.addLayout(in_top)

        in_cols = QHBoxLayout()
        in_cols.setSpacing(14)
        self.lbl_ins_syn = QLabel("📘 Syntaktische Analyse (Naḥw / Iʿrāb): Bewege die Maus über ein beliebiges Wort oben.")
        self.lbl_ins_syn.setWordWrap(True)
        self.lbl_ins_syn.setStyleSheet("font-size: 12px; background: transparent;")
        self.lbl_ins_sem = QLabel("📗 Semantische Analyse (Dilāla / Muʿdscham): Bedeutung, Wurzel & klassische Gelehrten-Quellen.")
        self.lbl_ins_sem.setWordWrap(True)
        self.lbl_ins_sem.setStyleSheet("font-size: 12px; background: transparent;")
        in_cols.addWidget(self.lbl_ins_syn, 1)
        in_cols.addWidget(self.lbl_ins_sem, 1)
        il.addLayout(in_cols)
        right.addWidget(self.inspector_card)

        root.addLayout(right, 1)

    # ------------------------------------------------------------------ Lifecycle & Theme
    def set_dark_mode(self, dark: bool) -> None:
        self._dark = dark
        self.comic_stage.set_dark_mode(dark)
        self.word_popover.set_dark_mode(dark)
        for words in self._scene_word_widgets:
            for ww in words:
                ww.set_dark_mode(dark)

    def set_language(self, lang: str) -> None:
        self.lang = lang
        is_ar = lang == "ar"
        self.comic_stage.set_language(lang)
        self.lbl_sb_title.setText("قِصَصُ القُرْآنِ (٢٥)" if is_ar else "Koran-Geschichten (25)")
        self.inp_search.setPlaceholderText("ابحث عن نبي أو قصة أو سورة…" if is_ar else "Prophet, Geschichte oder Sura suchen…")
        self.btn_play_all.setText("▶ استمع للقصة كاملةً (صوت + تظليل)" if is_ar else "▶ Ganze Geschichte (Audio + Highlighter)")
        self.btn_play_scene.setText("🔊 المشهد الحالي" if is_ar else "🔊 Aktuelle Szene")
        self.btn_stop.setText("⏹ إيقاف" if is_ar else "⏹ Stopp")
        self.btn_play_moral.setText("★ استمع للعبرة" if is_ar else "★ Lehre hören")
        self.btn_prev.setText("السابق →" if is_ar else "← Zurück")
        self.btn_next.setText("← التالي" if is_ar else "Weiter →")
        self._populate_categories()
        self._refresh_list()
        if self._current:
            self._render_story()

    def hideEvent(self, event) -> None:  # noqa: N802
        self.word_popover.hide()
        self.stop_narration()
        super().hideEvent(event)

    def refresh(self) -> None:
        self._data = self.store.get_quran_stories()
        self._stories = self._data.get("stories", [])
        self._refresh_list()
        if self._current:
            self.select_story(self._current["id"])

    # ------------------------------------------------------------------ Sidebar & Filtering
    def _completed_set(self) -> set[str]:
        return set(self.store.get_progress().get("completed_quran_stories", []))

    def _populate_categories(self) -> None:
        self.cmb_cat.blockSignals(True)
        self.cmb_cat.clear()
        is_ar = self.lang == "ar"
        self.cmb_cat.addItem("جميع القصص (٢٥)" if is_ar else "Alle 25 Koran-Geschichten", "")
        seen: set[str] = set()
        for st in self._stories:
            key = st["category_de"]
            if key not in seen:
                seen.add(key)
                self.cmb_cat.addItem(st["category_ar"] if is_ar else key, key)
        self.cmb_cat.blockSignals(False)

    def _refresh_list(self) -> None:
        q = self.inp_search.text().strip().lower()
        cat = self.cmb_cat.currentData() or ""
        done = self._completed_set()
        self.lbl_sb_prog.setText(f"{len(done)} / {len(self._stories)} ✓")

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
                f"{mark} #{st['number']:02d} · {st['title_ar']}\n    {st['surah_ref']}"
                if is_ar
                else f"{mark} #{st['number']:02d} · {st['title_de']}\n    {st['title_ar']}"
            )
            it = QListWidgetItem(label)
            it.setData(Qt.ItemDataRole.UserRole, st["id"])
            self.lst_stories.addItem(it)
            if self._current and st["id"] == self._current["id"]:
                self.lst_stories.setCurrentItem(it)

    def _on_list_clicked(self, item: QListWidgetItem) -> None:
        sid = item.data(Qt.ItemDataRole.UserRole)
        if sid:
            self.select_story(sid)

    def _step_story(self, delta: int) -> None:
        if not self._filtered or not self._current:
            return
        ids = [s["id"] for s in self._filtered]
        idx = ids.index(self._current["id"]) if self._current["id"] in ids else 0
        self.select_story(ids[(idx + delta) % len(ids)])

    def select_story(self, story_id: str) -> None:
        self.stop_narration()
        self.word_popover.hide()
        found = next((s for s in self._stories if s["id"] == story_id), None)
        if not found:
            return
        self._current = found
        self._active_scene_idx = 0
        self._render_story()
        # Sync list selection
        for i in range(self.lst_stories.count()):
            it = self.lst_stories.item(i)
            if it.data(Qt.ItemDataRole.UserRole) == story_id:
                self.lst_stories.setCurrentRow(i)
                break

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
        self._refresh_list()
        self.progress_changed.emit()

    def _update_read_button(self) -> None:
        if not self._current:
            return
        is_done = self._current["id"] in self._completed_set()
        if self.lang == "ar":
            self.btn_mark_read.setText("✓ تمّت القراءة" if is_done else "○ تحديد كمقروءة")
        else:
            self.btn_mark_read.setText("✓ Gelernt" if is_done else "○ Als gelernt markieren")
        self.btn_mark_read.setProperty("class", "tealBtn" if is_done else "secondaryBtn")
        self.btn_mark_read.style().unpolish(self.btn_mark_read)
        self.btn_mark_read.style().polish(self.btn_mark_read)

    # ------------------------------------------------------------------ Rendering Interactive Story Text
    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def _on_display_toggle(self) -> None:
        self._show_latin = self.chk_latin.isChecked()
        self._show_de = self.chk_de.isChecked()
        if self._current:
            self._render_story()

    def _render_story(self) -> None:
        st = self._current
        if not st:
            return

        self.lbl_story_badge.setText(f"#{st['number']:02d} · {st['surah_ref']}")
        self.lbl_story_title.setText(st["title_ar"] if self.lang == "ar" else f"{st['title_de']}  —  {st['title_ar']}")
        self._update_read_button()
        self.comic_stage.set_story(st, active_panel=self._active_scene_idx)

        self._clear_layout(self.scroll_lay)
        self._scene_frames = []
        self._scene_word_widgets = []

        avail_w = max(720, self.scroll.viewport().width() - 56)
        total_h = 20

        for s_idx, sc in enumerate(st.get("scenes", [])):
            box = QFrame()
            box.setProperty("class", "carouselHero" if s_idx == self._active_scene_idx else "card")
            bl = QVBoxLayout(box)
            bl.setContentsMargins(14, 10, 14, 12)
            bl.setSpacing(6)

            # Scene header + quick play button
            sh = QHBoxLayout()
            sh.setSpacing(8)
            badge = QLabel(sc["panel_caption_de"])
            badge.setProperty("class", "badgeCedar" if s_idx == self._active_scene_idx else "badgeNeutral")
            btn_sc_play = QPushButton("🔊 استماع + تظليل" if self.lang == "ar" else "🔊 Anhören + Highlighter")
            btn_sc_play.setProperty("class", "secondaryBtn")
            btn_sc_play.clicked.connect(lambda _=False, i=s_idx: self.play_scene(i, auto_chain=False))
            sh.addWidget(badge)
            sh.addStretch(1)
            sh.addWidget(btn_sc_play)
            bl.addLayout(sh)

            # Interactive RTL Arabic Word Flow (every word hoverable & highlighted!)
            flow_host = QWidget()
            flow_host.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            flow = RTLFlowLayout(flow_host, margin=2, h_spacing=6, v_spacing=6)
            w_list: list[HoverableQuranWord] = []
            for wd in sc.get("words", []):
                w_lbl = HoverableQuranWord(wd, dark=self._dark)
                w_lbl.hovered.connect(self._on_word_hovered)
                w_lbl.unhovered.connect(self._on_word_unhovered)
                w_lbl.clicked.connect(self._on_word_clicked)
                flow.addWidget(w_lbl)
                w_list.append(w_lbl)
            flow_h = max(48, flow.heightForWidth(avail_w) + 6)
            flow_host.setMinimumHeight(flow_h)
            bl.addWidget(flow_host)

            extra_h = 62
            if self._show_latin:
                lat = QLabel(sc.get("latin", ""))
                lat.setProperty("class", "muted")
                lat.setWordWrap(True)
                lat.setStyleSheet("font-size: 12px; font-style: italic;")
                bl.addWidget(lat)
                extra_h += 24

            if self._show_de:
                de = QLabel(sc.get("de", ""))
                de.setWordWrap(True)
                de.setStyleSheet("font-size: 14px; font-weight: 600;")
                bl.addWidget(de)
                extra_h += 28

            card_h = flow_h + extra_h
            box.setMinimumHeight(card_h)
            total_h += card_h + 12

            self.scroll_lay.addWidget(box)
            self._scene_frames.append(box)
            self._scene_word_widgets.append(w_list)

        # Moral / Simple Lesson Card at bottom
        moral_box = QFrame()
        moral_box.setProperty("class", "hintBox")
        moral_box.setMinimumHeight(104)
        ml = QVBoxLayout(moral_box)
        ml.setContentsMargins(14, 10, 14, 10)
        ml.setSpacing(4)
        mh = QHBoxLayout()
        m_tag = QLabel("★ العِبْرَةُ وَالدَّرْسُ" if self.lang == "ar" else "★ Einfache Erklärung & Lehre der Geschichte")
        m_tag.setProperty("class", "badgeTeal")
        mh.addWidget(m_tag)
        mh.addStretch(1)
        ml.addLayout(mh)

        m_ar = QLabel(st.get("moral_ar", ""))
        m_ar.setFont(QFont("Amiri", 18, QFont.Weight.Bold))
        m_ar.setAlignment(Qt.AlignmentFlag.AlignRight)
        m_ar.setWordWrap(True)
        m_de = QLabel(st.get("moral_de", ""))
        m_de.setWordWrap(True)
        m_de.setStyleSheet("font-size: 13px; font-weight: 600;")
        ml.addWidget(m_ar)
        ml.addWidget(m_de)
        self.scroll_lay.addWidget(moral_box)
        self.scroll_lay.addStretch(1)

        total_h += 126
        self.scroll_body.setMinimumHeight(total_h)
        self.scroll_body.updateGeometry()
        self.scroll.verticalScrollBar().setValue(0)

        # Pre-populate docked inspector with first key word of Scene 1
        if st.get("scenes") and st["scenes"][0].get("words"):
            self._update_inspector(st["scenes"][0]["words"][0])

    # ------------------------------------------------------------------ Hover & Click Scholarly Analysis
    def _on_word_hovered(self, widget: HoverableQuranWord, word_data: dict[str, Any]) -> None:
        self._hide_pop_timer.stop()
        self.word_popover.show_for_word(widget, word_data, dark=self._dark)
        self._update_inspector(word_data)

    def _on_word_unhovered(self) -> None:
        self._hide_pop_timer.start()

    def _on_word_clicked(self, word_data: dict[str, Any]) -> None:
        self._update_inspector(word_data)
        ar = str(word_data.get("ar", "")).strip()
        if ar and ar != "ﷺ":
            self.audio.play_arabic(ar)

    def _update_inspector(self, wd: dict[str, Any]) -> None:
        self.lbl_ins_word.setText(f"{wd.get('ar', '')}  =  {wd.get('de', '')}")
        self.lbl_ins_meta.setText(f"Wurzel: {wd.get('root', '—')}  ·  {wd.get('pos', '—')}")
        self.lbl_ins_syn.setText(
            f"📘 <b>Syntaktisch ({wd.get('syntax_source', 'Ibn ʿAqīl')}):</b> {wd.get('syntax_de', '')}"
        )
        self.lbl_ins_sem.setText(
            f"📗 <b>Semantisch ({wd.get('semantic_source', 'al-Chalīl / as-Suyūṭī')}):</b> {wd.get('semantic_de', '')}"
        )

    # ------------------------------------------------------------------ Audio + Live Word Highlighter
    def _on_comic_panel_clicked(self, scene_idx: int) -> None:
        self.play_scene(scene_idx, auto_chain=False)

    def play_full_story(self) -> None:
        self.play_scene(0, auto_chain=True)

    def play_scene(self, scene_idx: int, *, auto_chain: bool = False) -> None:
        st = self._current
        if not st or not (0 <= scene_idx < len(st.get("scenes", []))):
            return
        self.stop_narration()
        self._active_scene_idx = scene_idx
        self._hl_scene_idx = scene_idx
        self._hl_word_idx = -1
        self._hl_auto_chain = auto_chain
        self.comic_stage.set_active_panel(scene_idx)
        self._highlight_active_scene_frame()

        sc = st["scenes"][scene_idx]
        words_cnt = max(1, len(sc.get("words", [])))
        # Calibrate word-by-word highlighter speed to match natural neural Arabic cadence (~430ms/word)
        ms_per_word = 540 if self.audio.slow_mode else 430
        self._hl_timer.setInterval(ms_per_word)

        self.audio.play_arabic(sc["ar"])
        self._tick_word_highlighter()
        self._hl_timer.start()

    def _tick_word_highlighter(self) -> None:
        # Clear previous highlight
        for w_list in self._scene_word_widgets:
            for ww in w_list:
                ww.set_spoken(False)

        if not (0 <= self._hl_scene_idx < len(self._scene_word_widgets)):
            self._hl_timer.stop()
            return

        w_list = self._scene_word_widgets[self._hl_scene_idx]
        self._hl_word_idx += 1
        if self._hl_word_idx < len(w_list):
            cur_w = w_list[self._hl_word_idx]
            cur_w.set_spoken(True)
            self._update_inspector(cur_w.word_data)
            return

        # Finished current scene!
        self._hl_timer.stop()
        if self._hl_auto_chain and self._current and (self._hl_scene_idx + 1) < len(self._current.get("scenes", [])):
            QTimer.singleShot(450, lambda nxt=self._hl_scene_idx + 1: self.play_scene(nxt, auto_chain=True))

    def stop_narration(self) -> None:
        self._hl_timer.stop()
        self._hl_auto_chain = False
        for w_list in self._scene_word_widgets:
            for ww in w_list:
                ww.set_spoken(False)

    def _play_moral(self) -> None:
        if self._current and self._current.get("moral_ar"):
            self.audio.play_arabic(self._current["moral_ar"])

    def _highlight_active_scene_frame(self) -> None:
        for idx, fr in enumerate(self._scene_frames):
            want = "carouselHero" if idx == self._active_scene_idx else "card"
            if fr.property("class") != want:
                fr.setProperty("class", want)
                fr.style().unpolish(fr)
                fr.style().polish(fr)
        if 0 <= self._active_scene_idx < len(self._scene_frames):
            self.scroll.ensureWidgetVisible(self._scene_frames[self._active_scene_idx])
