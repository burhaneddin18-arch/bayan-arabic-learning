"""
Tab 8: Bayan Level C (Stufe C · Klassische Grammatik, Iʿrāb & Lyrik).
Complete 12-Part / 68-Chapter curriculum covering the ENTIRE book
'Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik' (شَرْحُ ابْنِ عَقِيلٍ عَلَى أَلْفِيَّةِ ابْنِ مَالِكٍ):
  - Combined live animation stage (Scholarly Majlis + Visual Iʿrāb Blocks, toggleable!)
  - A. Lyrik & Verse (Calligraphic 2-hemistich Alfiyya verses + 100% local MP3 recitation)
  - B. Ibn ʿAqīl Erklärung (Bilingual Sharḥ, Golden Rule, Terms & clickable Schawāhid)
  - C. Iʿrāb & Grammatik-Animation (Color-coded clickable word blocks synced with stage)
  - D. Training & 100 %-Check (Alfiyya verse cloze + 2 Iʿrāb quizzes persisted in progress.json)
"""

from __future__ import annotations

import re
from typing import Any

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.models import ProgressUpdateRequest
from app.template_store import TemplateStore
from qt_app.audio_engine import OfflineAudioEngine
from qt_app.grammar_mindmap import GrammarMindmapWidget
from qt_app.i18n import tr
from qt_app.ibn_aqil_animation import IRAB_COLORS, IbnAqilAnimationWidget

DIACRITIC_STRIP_RE = re.compile(r"[\u064B-\u065F\u0670\u0640\s.,!?؟،:؛\"'()«»—\-]+")


def _norm_ar(text: str) -> str:
    s = DIACRITIC_STRIP_RE.sub("", (text or "").strip())
    return s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")


class LevelCView(QWidget):
    """Level C module: Complete Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik (12 parts / 68 chapters)."""

    progress_changed = Signal()

    def __init__(self, store: TemplateStore, audio: OfflineAudioEngine, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"

        self._data: dict[str, Any] = self.store.get_levelc_ibnaqil()
        self._parts: list[dict[str, Any]] = self._data.get("parts", [])
        self._chapters: list[dict[str, Any]] = self._data.get("chapters", [])
        self._filtered: list[dict[str, Any]] = list(self._chapters)
        self._current: dict[str, Any] | None = self._chapters[0] if self._chapters else None
        self._active_subtab: int = 0

        self._seq_timer = QTimer(self)
        self._seq_timer.setInterval(5200)
        self._seq_timer.timeout.connect(self._play_next_verse)
        self._play_queue: list[tuple[str, str]] = []

        self._cloze_solved: dict[int, bool] = {}
        self._quiz_solved: dict[int, bool] = {}
        self._cloze_widgets: list[dict[str, Any]] = []
        self._quiz_widgets: list[dict[str, Any]] = []

        self._build_ui()
        self._populate_part_filter()
        self._refresh_list()
        if self._current:
            self.select_chapter(self._current["id"])
        self.set_language("de")

    # ------------------------------------------------------------------ UI Build
    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(14)

        # ==================== LEFT SIDEBAR ====================
        sidebar = QFrame()
        sidebar.setProperty("class", "card")
        sidebar.setFixedWidth(326)
        sb_lay = QVBoxLayout(sidebar)
        sb_lay.setContentsMargins(12, 12, 12, 12)
        sb_lay.setSpacing(8)

        sb_head = QHBoxLayout()
        self.lbl_sb_title = QLabel()
        self.lbl_sb_title.setProperty("class", "h2")
        self.lbl_sb_prog = QLabel("0 / 68 ✓")
        self.lbl_sb_prog.setProperty("class", "badgeTeal")
        sb_head.addWidget(self.lbl_sb_title, 1)
        sb_head.addWidget(self.lbl_sb_prog)
        sb_lay.addLayout(sb_head)

        self.bar_total = QProgressBar()
        self.bar_total.setRange(0, max(1, len(self._chapters)))
        self.bar_total.setTextVisible(False)
        sb_lay.addWidget(self.bar_total)

        self.cmb_part = QComboBox()
        self.cmb_part.currentIndexChanged.connect(self._apply_filters)
        sb_lay.addWidget(self.cmb_part)

        self.inp_search = QLineEdit()
        self.inp_search.textChanged.connect(self._apply_filters)
        sb_lay.addWidget(self.inp_search)

        f_row = QHBoxLayout()
        f_row.setSpacing(6)
        self.status_filter = "all"
        self.btn_f_all = QPushButton()
        self.btn_f_open = QPushButton()
        self.btn_f_done = QPushButton()
        for key, btn in (("all", self.btn_f_all), ("open", self.btn_f_open), ("done", self.btn_f_done)):
            btn.setProperty("class", "pillBtn")
            btn.clicked.connect(lambda _=False, k=key: self._set_status_filter(k))
            f_row.addWidget(btn)
        sb_lay.addLayout(f_row)

        self.list_chapters = QListWidget()
        self.list_chapters.currentRowChanged.connect(self._on_list_row_changed)
        sb_lay.addWidget(self.list_chapters, 1)
        root.addWidget(sidebar)

        # ==================== RIGHT STAGE ====================
        stage = QWidget()
        st_lay = QVBoxLayout(stage)
        st_lay.setContentsMargins(0, 0, 0, 0)
        st_lay.setSpacing(9)

        top_strip = QHBoxLayout()
        top_strip.setSpacing(6)
        self.lbl_meta = QLabel()
        self.lbl_meta.setProperty("class", "badgeCedar")
        self.lbl_status = QLabel()
        self.lbl_status.setProperty("class", "badgeNeutral")

        # 3-Way Animation Mode Toggle (Combined / Majlis / Iʿrāb)
        self.btn_mode_combined = QPushButton()
        self.btn_mode_majlis = QPushButton()
        self.btn_mode_irab = QPushButton()
        for mode_key, btn in (
            ("combined", self.btn_mode_combined),
            ("majlis", self.btn_mode_majlis),
            ("irab", self.btn_mode_irab),
        ):
            btn.setProperty("class", "pillBtn")
            btn.clicked.connect(lambda _=False, m=mode_key: self._set_anim_mode(m))

        self.btn_anim_toggle = QPushButton()
        self.btn_anim_toggle.setProperty("class", "secondaryBtn")
        self.btn_anim_toggle.clicked.connect(self._toggle_anim)

        self.btn_prev = QPushButton()
        self.btn_prev.setProperty("class", "secondaryBtn")
        self.btn_prev.clicked.connect(lambda: self._step(-1))

        self.btn_next = QPushButton()
        self.btn_next.setProperty("class", "secondaryBtn")
        self.btn_next.clicked.connect(lambda: self._step(1))

        top_strip.addWidget(self.lbl_meta)
        top_strip.addWidget(self.lbl_status)
        top_strip.addStretch(1)
        top_strip.addWidget(self.btn_mode_combined)
        top_strip.addWidget(self.btn_mode_majlis)
        top_strip.addWidget(self.btn_mode_irab)
        top_strip.addWidget(self.btn_anim_toggle)
        top_strip.addWidget(self.btn_prev)
        top_strip.addWidget(self.btn_next)
        st_lay.addLayout(top_strip)

        # Combined Scholarly Majlis + Visual Iʿrāb Animation Stage
        self.anim = IbnAqilAnimationWidget()
        self.anim.clicked.connect(self._play_all_verses)
        st_lay.addWidget(self.anim)

        # 5 Guided Sub-Tabs (A Verses · B Deep Sharḥ · C Grammar Mindmap · D Iʿrāb · E 100% Training)
        sub_bar = QFrame()
        sub_bar.setObjectName("NavPillBar")
        sub_lay = QHBoxLayout(sub_bar)
        sub_lay.setContentsMargins(4, 4, 4, 4)
        sub_lay.setSpacing(3)
        self.sub_buttons: list[QPushButton] = []
        for idx in range(5):
            b = QPushButton()
            b.setProperty("class", "navTab")
            b.clicked.connect(lambda _=False, i=idx: self._switch_subtab(i))
            sub_lay.addWidget(b, 1)
            self.sub_buttons.append(b)
        st_lay.addWidget(sub_bar)

        self.sub_stack = QStackedWidget()
        self.sub_stack.addWidget(self._build_tab_verses())
        self.sub_stack.addWidget(self._build_tab_sharh())
        self.sub_stack.addWidget(self._build_tab_mindmap())
        self.sub_stack.addWidget(self._build_tab_irab())
        self.sub_stack.addWidget(self._build_tab_training())
        st_lay.addWidget(self.sub_stack, 1)

        root.addWidget(stage, 1)
        self._set_anim_mode("combined")
        self._switch_subtab(0)

    # ------------------------------------------------------------------ Sub-Tab A: Alfiyya Verses
    def _build_tab_verses(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        ctrl = QHBoxLayout()
        self.btn_play_verses = QPushButton()
        self.btn_play_verses.setProperty("class", "primaryBtn")
        self.btn_play_verses.clicked.connect(self._play_all_verses)

        self.btn_stop_verses = QPushButton()
        self.btn_stop_verses.setProperty("class", "secondaryBtn")
        self.btn_stop_verses.clicked.connect(self._stop_sequence)

        self.chk_latin = QCheckBox()
        self.chk_latin.setChecked(True)
        self.chk_latin.toggled.connect(self._render_verses)

        self.chk_german = QCheckBox()
        self.chk_german.setChecked(True)
        self.chk_german.toggled.connect(self._render_verses)

        ctrl.addWidget(self.btn_play_verses)
        ctrl.addWidget(self.btn_stop_verses)
        ctrl.addStretch(1)
        ctrl.addWidget(self.chk_latin)
        ctrl.addWidget(self.chk_german)
        lay.addLayout(ctrl)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self._verses_body = QWidget()
        self._verses_lay = QVBoxLayout(self._verses_body)
        self._verses_lay.setContentsMargins(6, 6, 6, 12)
        self._verses_lay.setSpacing(12)
        scroll.setWidget(self._verses_body)
        lay.addWidget(scroll, 1)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_sharh = QPushButton()
        self.btn_go_sharh.setProperty("class", "tealBtn")
        self.btn_go_sharh.clicked.connect(lambda: self._switch_subtab(1))
        foot.addWidget(self.btn_go_sharh)
        lay.addLayout(foot)
        return page

    # ------------------------------------------------------------------ Sub-Tab B: Deep Ibn ʿAqīl Commentary
    def _build_tab_sharh(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self._sharh_body = QWidget()
        self._sharh_lay = QVBoxLayout(self._sharh_body)
        self._sharh_lay.setContentsMargins(6, 6, 6, 16)
        self._sharh_lay.setSpacing(12)
        scroll.setWidget(self._sharh_body)
        lay.addWidget(scroll, 1)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_mindmap = QPushButton()
        self.btn_go_mindmap.setProperty("class", "tealBtn")
        self.btn_go_mindmap.clicked.connect(lambda: self._switch_subtab(2))
        foot.addWidget(self.btn_go_mindmap)
        lay.addLayout(foot)
        return page

    # ------------------------------------------------------------------ Sub-Tab C: Interactive Grammar Mindmap
    def _build_tab_mindmap(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.btn_mm_chapter = QPushButton()
        self.btn_mm_chapter.setProperty("class", "pillBtn")
        self.btn_mm_chapter.clicked.connect(lambda: self._set_mindmap_view("chapter"))

        self.btn_mm_overview = QPushButton()
        self.btn_mm_overview.setProperty("class", "pillBtn")
        self.btn_mm_overview.clicked.connect(lambda: self._set_mindmap_view("overview"))

        self.lbl_mm_hint = QLabel()
        self.lbl_mm_hint.setProperty("class", "muted")

        bar.addWidget(self.btn_mm_chapter)
        bar.addWidget(self.btn_mm_overview)
        bar.addSpacing(8)
        bar.addWidget(self.lbl_mm_hint, 1)
        lay.addLayout(bar)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.mindmap = GrammarMindmapWidget()
        self.mindmap.node_selected.connect(self._on_mindmap_node_selected)
        self.mindmap.part_selected.connect(self._on_mindmap_part_selected)
        scroll.setWidget(self.mindmap)
        lay.addWidget(scroll, 1)

        # Inspector card for clicked Mindmap node
        self.mm_inspector = QFrame()
        self.mm_inspector.setProperty("class", "card")
        ins_lay = QHBoxLayout(self.mm_inspector)
        ins_lay.setContentsMargins(14, 8, 14, 8)
        ins_lay.setSpacing(10)
        self.lbl_mm_sel_badge = QLabel("🧠")
        self.lbl_mm_sel_badge.setProperty("class", "badgeCedar")
        self.lbl_mm_sel_text = QLabel()
        self.lbl_mm_sel_text.setWordWrap(True)
        self.btn_mm_speak = QPushButton("🔊")
        self.btn_mm_speak.setProperty("class", "secondaryBtn")
        self.btn_mm_speak.setFixedWidth(46)
        self.btn_mm_speak.clicked.connect(self._speak_selected_mm_node)
        self._last_mm_ar: str = ""
        ins_lay.addWidget(self.lbl_mm_sel_badge)
        ins_lay.addWidget(self.lbl_mm_sel_text, 1)
        ins_lay.addWidget(self.btn_mm_speak)
        lay.addWidget(self.mm_inspector)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_irab = QPushButton()
        self.btn_go_irab.setProperty("class", "tealBtn")
        self.btn_go_irab.clicked.connect(lambda: self._switch_subtab(3))
        foot.addWidget(self.btn_go_irab)
        lay.addLayout(foot)

        self._mm_view = "chapter"
        return page

    # ------------------------------------------------------------------ Sub-Tab D: Interactive Iʿrāb & Grammar Animation
    def _build_tab_irab(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        top_bar = QHBoxLayout()
        self.lbl_irab_demo = QLabel()
        self.lbl_irab_demo.setProperty("class", "h2")
        self.lbl_irab_demo.setWordWrap(True)

        self.btn_trigger_anim = QPushButton()
        self.btn_trigger_anim.setProperty("class", "primaryBtn")
        self.btn_trigger_anim.clicked.connect(self._trigger_irab_demo)

        top_bar.addWidget(self.lbl_irab_demo, 1)
        top_bar.addWidget(self.btn_trigger_anim)
        lay.addLayout(top_bar)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self._irab_body = QWidget()
        self._irab_lay = QVBoxLayout(self._irab_body)
        self._irab_lay.setContentsMargins(6, 6, 6, 12)
        self._irab_lay.setSpacing(10)
        scroll.setWidget(self._irab_body)
        lay.addWidget(scroll, 1)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_train = QPushButton()
        self.btn_go_train.setProperty("class", "tealBtn")
        self.btn_go_train.clicked.connect(lambda: self._switch_subtab(4))
        foot.addWidget(self.btn_go_train)
        lay.addLayout(foot)
        return page

    # ------------------------------------------------------------------ Sub-Tab D: Verse Cloze + Iʿrāb Training (100 %)
    def _build_tab_training(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        meter_card = QFrame()
        meter_card.setProperty("class", "card")
        mc_lay = QVBoxLayout(meter_card)
        mc_lay.setContentsMargins(12, 8, 12, 8)
        mc_lay.setSpacing(5)
        m_row = QHBoxLayout()
        self.lbl_meter_title = QLabel()
        self.lbl_meter_title.setProperty("class", "h2")
        self.lbl_meter_pct = QLabel("0 %")
        self.lbl_meter_pct.setProperty("class", "badgeTeal")
        m_row.addWidget(self.lbl_meter_title, 1)
        m_row.addWidget(self.lbl_meter_pct)
        self.bar_mastery = QProgressBar()
        self.bar_mastery.setRange(0, 100)
        self.bar_mastery.setTextVisible(False)
        mc_lay.addLayout(m_row)
        mc_lay.addWidget(self.bar_mastery)
        lay.addWidget(meter_card)

        self.banner_100 = QFrame()
        self.banner_100.setObjectName("BannerC100")
        self.banner_100.setStyleSheet(
            "QFrame#BannerC100 { background: #E6F5F2; border: 2px solid #0F766E; border-radius: 14px; }"
        )
        b_lay = QHBoxLayout(self.banner_100)
        b_lay.setContentsMargins(14, 10, 14, 10)
        self.lbl_banner_100 = QLabel()
        self.lbl_banner_100.setStyleSheet("color: #0F766E; font-weight: 800; font-size: 13px; border: none; background: transparent;")
        self.lbl_banner_100.setWordWrap(True)
        self.btn_next_chapter = QPushButton()
        self.btn_next_chapter.setProperty("class", "tealBtn")
        self.btn_next_chapter.clicked.connect(lambda: self._step(1))
        b_lay.addWidget(self.lbl_banner_100, 1)
        b_lay.addWidget(self.btn_next_chapter)
        self.banner_100.setVisible(False)
        lay.addWidget(self.banner_100)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self._train_body = QWidget()
        self._train_lay = QVBoxLayout(self._train_body)
        self._train_lay.setContentsMargins(6, 6, 6, 14)
        self._train_lay.setSpacing(10)
        scroll.setWidget(self._train_body)
        lay.addWidget(scroll, 1)
        return page

    # ------------------------------------------------------------------ Helpers
    def _clear_layout(self, layout: QVBoxLayout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
            elif item.layout() is not None:
                self._clear_child_layout(item.layout())

    def _clear_child_layout(self, lay) -> None:
        while lay.count():
            item = lay.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
            elif item.layout() is not None:
                self._clear_child_layout(item.layout())

    def _completed_set(self) -> set[str]:
        return set(self.store.get_progress().get("completed_ibnaqil", []))

    def _mark_chapter_completed(self, chapter_id: str) -> None:
        prog = self.store.get_progress()
        done = set(prog.get("completed_ibnaqil", []))
        if chapter_id in done:
            return
        done.add(chapter_id)
        self.store.save_progress(
            ProgressUpdateRequest(
                mastered_letters=prog.get("mastered_letters", []),
                mastered_words=prog.get("mastered_words", []),
                completed_stories=prog.get("completed_stories", []),
                completed_nasreddin=prog.get("completed_nasreddin", []),
                completed_ibnaqil=sorted(done),
                quiz_correct=int(prog.get("quiz_correct", 0)),
                quiz_total=int(prog.get("quiz_total", 0)),
            )
        )
        self._refresh_list(keep_selection=True)
        self._update_header_badges()
        self.progress_changed.emit()

    # ------------------------------------------------------------------ Public API
    def refresh(self) -> None:
        self._data = self.store.get_levelc_ibnaqil()
        self._parts = self._data.get("parts", [])
        self._chapters = self._data.get("chapters", [])
        self._populate_part_filter()
        self._apply_filters()
        if self._current:
            self.select_chapter(self._current["id"])

    def set_dark_mode(self, dark: bool) -> None:
        self.mindmap.set_dark_mode(dark)

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.anim.set_language(lang)
        self.mindmap.set_language(lang)

        self.lbl_sb_title.setText(tr(lang, "lcSidebarTitle"))
        self.inp_search.setPlaceholderText(tr(lang, "lcSearchPlaceholder"))
        self.btn_f_all.setText(tr(lang, "l2FilterAll"))
        self.btn_f_open.setText(tr(lang, "l2FilterOpen"))
        self.btn_f_done.setText(tr(lang, "l2FilterDone"))
        self.btn_prev.setText(tr(lang, "prev"))
        self.btn_next.setText(tr(lang, "next"))

        self.btn_mode_combined.setText(tr(lang, "lcModeCombined"))
        self.btn_mode_majlis.setText(tr(lang, "lcModeMajlis"))
        self.btn_mode_irab.setText(tr(lang, "lcModeIrab"))
        self.btn_anim_toggle.setText(tr(lang, "lcAnimPause" if self.anim.is_playing() else "lcAnimPlay"))

        sub_keys = ("lcSubVerses", "lcSubSharh", "lcSubMindmap", "lcSubIrab", "lcSubTrain")
        for b, k in zip(self.sub_buttons, sub_keys):
            b.setText(tr(lang, k))

        self.btn_play_verses.setText(tr(lang, "lcPlayVerses"))
        self.btn_stop_verses.setText(tr(lang, "l2Stop"))
        self.chk_latin.setText(tr(lang, "l2ShowLatin"))
        self.chk_german.setText(tr(lang, "l2ShowGerman"))
        self.btn_go_sharh.setText(tr(lang, "lcGoSharh"))
        self.btn_go_mindmap.setText(tr(lang, "lcGoMindmap"))
        self.btn_mm_chapter.setText(tr(lang, "lcMindmapChapter"))
        self.btn_mm_overview.setText(tr(lang, "lcMindmapOverview"))
        self.lbl_mm_hint.setText(tr(lang, "lcMindmapHint"))
        self.btn_go_irab.setText(tr(lang, "lcGoIrab"))
        self.btn_trigger_anim.setText(tr(lang, "lcTriggerAnim"))
        self.btn_go_train.setText(tr(lang, "lcGoTrain"))
        self.lbl_meter_title.setText(tr(lang, "lcMeterTitle"))
        self.lbl_banner_100.setText(tr(lang, "lcBanner100"))
        self.btn_next_chapter.setText(tr(lang, "lcNextChapter"))

        self._populate_part_filter()
        self._refresh_list(keep_selection=True)
        if self._current:
            self._render_all_tabs()

    # ------------------------------------------------------------------ Filters & Sidebar
    def _populate_part_filter(self) -> None:
        cur_data = self.cmb_part.currentData()
        self.cmb_part.blockSignals(True)
        self.cmb_part.clear()
        self.cmb_part.addItem(tr(self.lang, "lcAllParts"), "all")
        for pt in self._parts:
            lbl = pt["title_ar"] if self.lang == "ar" else pt["title_de"]
            self.cmb_part.addItem(lbl, pt["id"])
        idx = self.cmb_part.findData(cur_data)
        self.cmb_part.setCurrentIndex(max(0, idx))
        self.cmb_part.blockSignals(False)

    def _set_status_filter(self, key: str) -> None:
        self.status_filter = key
        for k, b in (("all", self.btn_f_all), ("open", self.btn_f_open), ("done", self.btn_f_done)):
            b.setProperty("active", "true" if k == key else "false")
            b.style().unpolish(b)
            b.style().polish(b)
        self._apply_filters()

    def _apply_filters(self) -> None:
        part_id = self.cmb_part.currentData() or "all"
        q = self.inp_search.text().strip().lower()
        done_set = self._completed_set()

        out: list[dict[str, Any]] = []
        for ch in self._chapters:
            if part_id != "all" and ch.get("part_id") != part_id:
                continue
            is_done = ch["id"] in done_set
            if self.status_filter == "done" and not is_done:
                continue
            if self.status_filter == "open" and is_done:
                continue
            if q:
                hay = " ".join(
                    [
                        str(ch.get("number", "")),
                        ch.get("title_de", ""),
                        ch.get("title_ar", ""),
                        ch.get("part_de", ""),
                        ch.get("sharh", {}).get("summary_de", ""),
                        " ".join(v.get("ar_full", "") for v in ch.get("verses", [])),
                    ]
                ).lower()
                if q not in hay:
                    continue
            out.append(ch)
        self._filtered = out
        self._refresh_list(keep_selection=True)

    def _refresh_list(self, *, keep_selection: bool = False) -> None:
        done_set = self._completed_set()
        total = len(self._chapters)
        self.lbl_sb_prog.setText(f"{len(done_set)} / {total} ✓")
        self.bar_total.setRange(0, max(1, total))
        self.bar_total.setValue(len(done_set))

        cur_id = self._current["id"] if (keep_selection and self._current) else None
        self.list_chapters.blockSignals(True)
        self.list_chapters.clear()
        sel_row = -1
        for row, ch in enumerate(self._filtered):
            mark = "✓ " if ch["id"] in done_set else "○ "
            num = f"#{ch['number']:02d}"
            line1 = f"{mark}{num} · {ch['title_ar']}"
            line2 = ch["part_ar"] if self.lang == "ar" else ch["title_de"]
            item = QListWidgetItem(f"{line1}\n   {line2}")
            item.setData(Qt.ItemDataRole.UserRole, ch["id"])
            self.list_chapters.addItem(item)
            if cur_id and ch["id"] == cur_id:
                sel_row = row
        if sel_row >= 0:
            self.list_chapters.setCurrentRow(sel_row)
        self.list_chapters.blockSignals(False)

    def _on_list_row_changed(self, row: int) -> None:
        if 0 <= row < len(self._filtered):
            self.select_chapter(self._filtered[row]["id"])

    def _step(self, delta: int) -> None:
        if not self._filtered or not self._current:
            return
        ids = [c["id"] for c in self._filtered]
        try:
            idx = ids.index(self._current["id"])
        except ValueError:
            idx = 0
        nxt = (idx + delta) % len(self._filtered)
        self.list_chapters.setCurrentRow(nxt)
        self.select_chapter(self._filtered[nxt]["id"])

    # ------------------------------------------------------------------ Animation & Sub-tabs
    def _set_anim_mode(self, mode: str) -> None:
        self.anim.set_mode(mode)
        for m, b in (
            ("combined", self.btn_mode_combined),
            ("majlis", self.btn_mode_majlis),
            ("irab", self.btn_mode_irab),
        ):
            b.setProperty("active", "true" if m == mode else "false")
            b.style().unpolish(b)
            b.style().polish(b)

    def _toggle_anim(self) -> None:
        playing = self.anim.toggle_play()
        self.btn_anim_toggle.setText(tr(self.lang, "lcAnimPause" if playing else "lcAnimPlay"))

    def _switch_subtab(self, index: int) -> None:
        self._active_subtab = index
        self.sub_stack.setCurrentIndex(index)
        # Give the Mindmap full stage height so the entire tree is visible at once!
        self.anim.setVisible(index != 2)
        for i, b in enumerate(self.sub_buttons):
            b.setProperty("active", "true" if i == index else "false")
            b.style().unpolish(b)
            b.style().polish(b)
        if index == 3:
            self.anim.trigger_rule_demo()

    # ------------------------------------------------------------------ Chapter Selection
    def select_chapter(self, chapter_id: str) -> None:
        self._stop_sequence()
        found = next((c for c in self._chapters if c["id"] == chapter_id), None)
        if not found:
            return
        self._current = found

        is_done = chapter_id in self._completed_set()
        self._cloze_solved = {i: is_done for i in range(len(found.get("verse_cloze", [])))}
        self._quiz_solved = {i: is_done for i in range(len(found.get("irab_exercises", [])))}

        first_v = (found.get("verses") or [{}])[0]
        self.anim.set_chapter(
            anim_mode=found.get("anim_mode", "word_sort"),
            accent=found.get("accent", "#B45309"),
            title_ar=found.get("title_ar", ""),
            title_de=found.get("title_de", ""),
            badge_text=f"#{found['number']:02d} · {found.get('level', 'C1')}",
            demo_label_de=found.get("anim_demo_label_de", ""),
            demo_label_ar=found.get("anim_demo_label_ar", ""),
            first_verse_ar=first_v.get("ar_full", found.get("title_ar", "")),
            first_verse_de=first_v.get("de", found.get("title_de", "")),
            irab_blocks=found.get("irab_blocks", []),
        )
        self._render_all_tabs()

    def _update_header_badges(self) -> None:
        if not self._current:
            return
        ch = self._current
        part_lbl = ch["part_ar"] if self.lang == "ar" else f"Teil {ch['part_number']}/12"
        self.lbl_meta.setText(f"#{ch['number']:02d} · {ch.get('level', 'C1')} · {part_lbl}")
        is_done = ch["id"] in self._completed_set()
        self.lbl_status.setText(tr(self.lang, "lcStatusDone" if is_done else "l2StatusOpen"))
        self.lbl_status.setProperty("class", "badgeTeal" if is_done else "badgeNeutral")
        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)

    def _render_all_tabs(self) -> None:
        self._update_header_badges()
        self._render_verses()
        self._render_sharh()
        self._render_mindmap()
        self._render_irab()
        self._render_training()

    # ------------------------------------------------------------------ Render A: Alfiyya Verses
    def _render_verses(self) -> None:
        self._clear_layout(self._verses_lay)
        if not self._current:
            return
        ch = self._current

        # Chapter calligraphic heading card
        hdr = QFrame()
        hdr.setProperty("class", "card")
        h_lay = QVBoxLayout(hdr)
        h_lay.setContentsMargins(16, 12, 16, 12)
        h_lay.setSpacing(4)
        l_ar = QLabel(ch["title_ar"])
        l_ar.setFont(QFont("Amiri", 18, QFont.Weight.Bold))
        l_ar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l_de = QLabel(f"{ch['part_de']} — {ch['title_de']}")
        l_de.setProperty("class", "muted")
        l_de.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l_de.setWordWrap(True)
        h_lay.addWidget(l_ar)
        h_lay.addWidget(l_de)
        self._verses_lay.addWidget(hdr)

        total_h = 92
        show_lat = self.chk_latin.isChecked()
        show_de = self.chk_german.isChecked()

        for idx, vs in enumerate(ch.get("verses", []), 1):
            card = QFrame()
            card.setProperty("class", "card")
            c_lay = QVBoxLayout(card)
            c_lay.setContentsMargins(16, 12, 16, 12)
            c_lay.setSpacing(6)

            top = QHBoxLayout()
            badge = QLabel(f"بَيْتٌ {idx} · {vs.get('meter', 'بَحْرُ الرَّجَزِ')}")
            badge.setProperty("class", "badgeCedar")
            btn_play = QPushButton("🔊 " + ("اِسْتَمِعْ لِلْبَيْتِ" if self.lang == "ar" else "Vers rezitieren (Lokal)"))
            btn_play.setProperty("class", "secondaryBtn")
            btn_play.clicked.connect(
                lambda _=False, a=vs["ar_full"], d=vs["de"]: self._speak_verse(a, d)
            )
            top.addWidget(badge)
            top.addStretch(1)
            top.addWidget(btn_play)
            c_lay.addLayout(top)

            # Classical two-hemistich layout: الصَّدْر ✦ العَجُز
            hem_row = QHBoxLayout()
            hem_row.setSpacing(14)
            lbl_ajuz = QLabel(vs["ar_ajuz"])
            lbl_ajuz.setFont(QFont("Amiri", 18, QFont.Weight.Bold))
            lbl_ajuz.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_ajuz.setWordWrap(True)

            star = QLabel("✦")
            star.setStyleSheet("color: #B45309; font-size: 16px; font-weight: 800;")
            star.setAlignment(Qt.AlignmentFlag.AlignCenter)
            star.setFixedWidth(24)

            lbl_sadr = QLabel(vs["ar_sadr"])
            lbl_sadr.setFont(QFont("Amiri", 18, QFont.Weight.Bold))
            lbl_sadr.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_sadr.setWordWrap(True)

            # In LTR, put Sadr on the right and Ajuz on the left (natural classical Arabic book layout!)
            if self.lang == "ar":
                hem_row.addWidget(lbl_sadr, 1)
                hem_row.addWidget(star)
                hem_row.addWidget(lbl_ajuz, 1)
            else:
                hem_row.addWidget(lbl_ajuz, 1)
                hem_row.addWidget(star)
                hem_row.addWidget(lbl_sadr, 1)
            c_lay.addLayout(hem_row)

            est_h = 118
            if show_lat:
                l_lat = QLabel(vs["latin"])
                l_lat.setProperty("class", "muted")
                l_lat.setAlignment(Qt.AlignmentFlag.AlignCenter)
                l_lat.setWordWrap(True)
                c_lay.addWidget(l_lat)
                est_h += 28
            if show_de:
                l_tr = QLabel(vs["de"])
                l_tr.setAlignment(Qt.AlignmentFlag.AlignCenter)
                l_tr.setWordWrap(True)
                c_lay.addWidget(l_tr)
                est_h += 38

            card.setMinimumHeight(est_h)
            self._verses_lay.addWidget(card)
            total_h += est_h + 14

        self._verses_lay.addStretch(1)
        self._verses_body.setMinimumHeight(total_h)
        self._verses_body.updateGeometry()

    def _speak_verse(self, ar_text: str, de_text: str) -> None:
        self.anim.set_speech(ar_text, de_text, speaker="malik", speaking_ticks=140)
        self.audio.play_arabic(ar_text)

    def _play_all_verses(self) -> None:
        self._stop_sequence()
        if not self._current:
            return
        self._play_queue = [(v["ar_full"], v["de"]) for v in self._current.get("verses", [])]
        if self._play_queue:
            self._play_next_verse()
            if self._play_queue:
                self._seq_timer.start()

    def _play_next_verse(self) -> None:
        if not self._play_queue:
            self._seq_timer.stop()
            return
        ar_t, de_t = self._play_queue.pop(0)
        self._speak_verse(ar_t, de_t)
        if not self._play_queue:
            self._seq_timer.stop()

    def _stop_sequence(self) -> None:
        self._seq_timer.stop()
        self._play_queue.clear()

    # ------------------------------------------------------------------ Render B: Deep Ibn ʿAqīl Sharḥ & Schawāhid
    def _render_sharh(self) -> None:
        self._clear_layout(self._sharh_lay)
        if not self._current:
            return
        ch = self._current
        sh = ch.get("sharh", {})
        total_h = 24

        # 1. Main Ibn ʿAqīl Commentary Card (Overview & Classical Arabic Text)
        c1 = QFrame()
        c1.setProperty("class", "card")
        c1_lay = QVBoxLayout(c1)
        c1_lay.setContentsMargins(16, 14, 16, 14)
        c1_lay.setSpacing(8)
        t1 = QLabel("📖 " + ("١. الشَّرْحُ الأَسَاسِيُّ لِلْإِمَامِ ابْنِ عَقِيلٍ" if self.lang == "ar" else "1. Ibn ʿAqīls Haupt-Erläuterung (الشَّرْحُ الأَسَاسِيُّ)"))
        t1.setProperty("class", "h2")
        c1_lay.addWidget(t1)

        if self.lang != "ar":
            lbl_de = QLabel(sh.get("summary_de", ""))
            lbl_de.setWordWrap(True)
            lbl_de.setStyleSheet("font-size: 13px; line-height: 1.5;")
            c1_lay.addWidget(lbl_de)

        lbl_ar = QLabel(sh.get("summary_ar", ""))
        lbl_ar.setFont(QFont("Amiri", 15))
        lbl_ar.setWordWrap(True)
        lbl_ar.setAlignment(Qt.AlignmentFlag.AlignRight)
        c1_lay.addWidget(lbl_ar)
        c1.setMinimumHeight(168)
        self._sharh_lay.addWidget(c1)
        total_h += 182

        # 2. Verse-by-Verse Detailed Interpretation (تفسير الأبيات بالتفصيل)
        v_comms = sh.get("verse_commentary", [])
        if v_comms:
            vc_card = QFrame()
            vc_card.setProperty("class", "card")
            vc_lay = QVBoxLayout(vc_card)
            vc_lay.setContentsMargins(16, 14, 16, 14)
            vc_lay.setSpacing(10)
            vt = QLabel("🖋 " + ("٢. تَفْسِيرُ الأَبْيَاتِ بِالتَّفْصِيلِ (بَيْتًا بَيْتًا)" if self.lang == "ar" else "2. Ausführliche Vers-für-Vers-Auslegung (تَفْسِيرُ الأَبْيَاتِ)"))
            vt.setProperty("class", "h2")
            vc_lay.addWidget(vt)
            vc_h = 54
            for vc in v_comms:
                box = QFrame()
                box.setProperty("class", "softBox")
                bl = QVBoxLayout(box)
                bl.setContentsMargins(12, 10, 12, 10)
                bl.setSpacing(5)
                vh = QLabel(f"بَيْتٌ {vc['verse_num']}:  {vc['ar_sadr']}  ✦  {vc['ar_ajuz']}")
                vh.setFont(QFont("Amiri", 15, QFont.Weight.Bold))
                vh.setWordWrap(True)
                vh.setAlignment(Qt.AlignmentFlag.AlignCenter)
                bl.addWidget(vh)

                if self.lang != "ar":
                    vd = QLabel(vc.get("explain_de", ""))
                    vd.setWordWrap(True)
                    vd.setStyleSheet("font-size: 13px; line-height: 1.48;")
                    bl.addWidget(vd)

                va = QLabel(vc.get("explain_ar", ""))
                va.setFont(QFont("Amiri", 14))
                va.setWordWrap(True)
                va.setAlignment(Qt.AlignmentFlag.AlignRight)
                va.setProperty("class", "muted")
                bl.addWidget(va)
                box.setMinimumHeight(148)
                vc_lay.addWidget(box)
                vc_h += 160
            vc_card.setMinimumHeight(vc_h)
            self._sharh_lay.addWidget(vc_card)
            total_h += vc_h + 14

        # 3. Grammatical Deep Architecture & Rationale (البنية النحوية والعلل)
        if sh.get("deep_logic_de") or sh.get("deep_logic_ar"):
            dl_card = QFrame()
            dl_card.setProperty("class", "card")
            dl_lay = QVBoxLayout(dl_card)
            dl_lay.setContentsMargins(16, 14, 16, 14)
            dl_lay.setSpacing(8)
            dt = QLabel("🏛 " + ("٣. البِنْيَةُ النَّحْوِيَّةُ وَسِرُّ القَاعِدَةِ" if self.lang == "ar" else "3. Grammatische Tiefenanalyse & System-Zusammenhang"))
            dt.setProperty("class", "h2")
            dl_lay.addWidget(dt)

            if self.lang != "ar" and sh.get("deep_logic_de"):
                d_de = QLabel(sh["deep_logic_de"])
                d_de.setWordWrap(True)
                d_de.setStyleSheet("font-size: 13px; line-height: 1.52;")
                dl_lay.addWidget(d_de)
            if sh.get("deep_logic_ar"):
                d_ar = QLabel(sh["deep_logic_ar"])
                d_ar.setFont(QFont("Amiri", 14))
                d_ar.setWordWrap(True)
                d_ar.setAlignment(Qt.AlignmentFlag.AlignRight)
                d_ar.setProperty("class", "muted")
                dl_lay.addWidget(d_ar)
            dl_card.setMinimumHeight(196)
            self._sharh_lay.addWidget(dl_card)
            total_h += 210

        # 4. Golden Rule Box + Pitfall & Practical Reading Tip
        rule_card = QFrame()
        rule_card.setObjectName("RuleCardC")
        rule_card.setStyleSheet(
            "QFrame#RuleCardC { background: #FEF3C7; border: 1.5px solid #D97706; border-radius: 14px; }"
        )
        r_lay = QVBoxLayout(rule_card)
        r_lay.setContentsMargins(15, 11, 15, 11)
        r_lay.setSpacing(5)
        rt = QLabel("★ " + ("٤. القَاعِدَةُ الذَّهَبِيَّةُ (خُلَاصَةُ ابْنِ عَقِيلٍ)" if self.lang == "ar" else "4. Goldene Merkregel (Ibn ʿAqīl)"))
        rt.setStyleSheet("color: #92400E; font-weight: 800; font-size: 12px; border: none; background: transparent;")
        r_txt = QLabel(sh.get("key_rule_ar", "") if self.lang == "ar" else f"{sh.get('key_rule_de', '')}\n{sh.get('key_rule_ar', '')}")
        r_txt.setWordWrap(True)
        r_txt.setStyleSheet("color: #78350F; font-size: 13px; font-weight: 600; border: none; background: transparent;")
        r_lay.addWidget(rt)
        r_lay.addWidget(r_txt)
        rule_card.setMinimumHeight(96)
        self._sharh_lay.addWidget(rule_card)
        total_h += 108

        if sh.get("pitfall_de") or sh.get("reading_tip_de"):
            tip_card = QFrame()
            tip_card.setProperty("class", "card")
            tl = QVBoxLayout(tip_card)
            tl.setContentsMargins(15, 12, 15, 12)
            tl.setSpacing(6)
            p_lbl = QLabel(
                ("⚠️ " + ("تَنْبِيهٌ وَخَطَأٌ شَائِعٌ: " + sh.get("pitfall_ar", "")))
                if self.lang == "ar"
                else ("⚠️ Häufige Stolperfalle: " + sh.get("pitfall_de", ""))
            )
            p_lbl.setWordWrap(True)
            p_lbl.setStyleSheet("font-size: 13px; font-weight: 600;")
            r_lbl = QLabel(
                ("💡 " + ("تَطْبِيقٌ فِي القِرَاءَةِ: " + sh.get("reading_tip_ar", "")))
                if self.lang == "ar"
                else ("💡 Praxis-Tipp beim Lesen: " + sh.get("reading_tip_de", ""))
            )
            r_lbl.setWordWrap(True)
            r_lbl.setProperty("class", "muted")
            tl.addWidget(p_lbl)
            tl.addWidget(r_lbl)
            tip_card.setMinimumHeight(108)
            self._sharh_lay.addWidget(tip_card)
            total_h += 120

        # 5. Step-by-Step Classical Iʿrāb Walkthrough
        wt = sh.get("irab_walkthrough") or {}
        if wt.get("steps"):
            wt_card = QFrame()
            wt_card.setProperty("class", "card")
            wl = QVBoxLayout(wt_card)
            wl.setContentsMargins(16, 14, 16, 14)
            wl.setSpacing(6)
            wh = QLabel("⚖️ " + ("٥. نَمُوذَجُ الإِعْرَابِ الكَامِلِ (خُطْوَةً بِخُطْوَةٍ)" if self.lang == "ar" else "5. Schrittweise klassische Iʿrāb-Musteranalyse"))
            wh.setProperty("class", "h2")
            wl.addWidget(wh)
            for st in wt["steps"]:
                row_txt = st["classical_ar"] if self.lang == "ar" else f"{st['explain_de']}   |   {st['classical_ar']}"
                sl = QLabel(f"• {row_txt}")
                sl.setWordWrap(True)
                sl.setStyleSheet("font-size: 13px;")
                wl.addWidget(sl)
            if wt.get("extra_de") and self.lang != "ar":
                ex_l = QLabel(wt["extra_de"])
                ex_l.setProperty("class", "muted")
                ex_l.setWordWrap(True)
                wl.addWidget(ex_l)
            wt_h = 84 + len(wt["steps"]) * 34
            wt_card.setMinimumHeight(wt_h)
            self._sharh_lay.addWidget(wt_card)
            total_h += wt_h + 14

        # 6. Key Classical Terms Row
        terms = sh.get("word_by_word", [])
        if terms:
            t_card = QFrame()
            t_card.setProperty("class", "card")
            tc_lay = QVBoxLayout(t_card)
            tc_lay.setContentsMargins(14, 10, 14, 10)
            tc_lay.setSpacing(6)
            th = QLabel("🔑 " + ("٦. المُصْطَلَحَاتُ النَّحْوِيَّةُ" if self.lang == "ar" else "6. Wichtige Fachbegriffe im Kapitel"))
            th.setProperty("class", "h2")
            tc_lay.addWidget(th)

            row = QHBoxLayout()
            row.setSpacing(8)
            for item in terms:
                box = QFrame()
                box.setProperty("class", "card")
                bl = QVBoxLayout(box)
                bl.setContentsMargins(10, 8, 10, 8)
                bl.setSpacing(2)
                wa = QLabel(item["ar"])
                wa.setFont(QFont("Amiri", 14, QFont.Weight.Bold))
                wa.setAlignment(Qt.AlignmentFlag.AlignCenter)
                wd = QLabel(item["de"])
                wd.setProperty("class", "badgeTeal")
                wd.setAlignment(Qt.AlignmentFlag.AlignCenter)
                wn = QLabel(item["note"])
                wn.setProperty("class", "muted")
                wn.setAlignment(Qt.AlignmentFlag.AlignCenter)
                wn.setWordWrap(True)
                bl.addWidget(wa)
                bl.addWidget(wd)
                bl.addWidget(wn)
                row.addWidget(box, 1)
            tc_lay.addLayout(row)
            t_card.setMinimumHeight(134)
            self._sharh_lay.addWidget(t_card)
            total_h += 148

        # 7. Classical Schawāhid (Clickable with 100% Local Neural Audio!)
        sh_head = QLabel("📜 " + ("٧. الشَّوَاهِدُ وَالأَمْثِلَةُ الكَلَاسِيكِيَّةُ (اُنْقُرْ لِلِاسْتِمَاعِ)" if self.lang == "ar" else "7. Klassische Schawāhid & Beispiele (Klicken = Natürliche Stimme)"))
        sh_head.setProperty("class", "h2")
        self._sharh_lay.addWidget(sh_head)
        total_h += 34

        for ex in ch.get("shawahid", []):
            ex_card = QFrame()
            ex_card.setProperty("class", "card")
            el = QVBoxLayout(ex_card)
            el.setContentsMargins(14, 10, 14, 10)
            el.setSpacing(4)
            top = QHBoxLayout()
            ar_l = QLabel(ex["ar"])
            ar_l.setFont(QFont("Amiri", 16, QFont.Weight.Bold))
            ar_l.setWordWrap(True)
            btn_sp = QPushButton("🔊 " + ("اِسْتَمِعْ" if self.lang == "ar" else "Hören"))
            btn_sp.setProperty("class", "secondaryBtn")
            btn_sp.clicked.connect(
                lambda _=False, a=ex["ar"], d=ex["de"]: self._speak_shahid(a, d)
            )
            top.addWidget(ar_l, 1)
            top.addWidget(btn_sp)
            el.addLayout(top)

            lat_de = QLabel(f"{ex['latin']} — {ex['de']}")
            lat_de.setWordWrap(True)
            el.addWidget(lat_de)

            note = QLabel(f"Iʿrāb-Hinweis: {ex['irab_note_de']}")
            note.setProperty("class", "muted")
            note.setWordWrap(True)
            el.addWidget(note)

            ex_card.setMinimumHeight(110)
            self._sharh_lay.addWidget(ex_card)
            total_h += 124

        self._sharh_lay.addStretch(1)
        self._sharh_body.setMinimumHeight(total_h)
        self._sharh_body.updateGeometry()

    def _speak_shahid(self, ar_text: str, de_text: str) -> None:
        self.anim.set_speech(ar_text, de_text, speaker="aqil", speaking_ticks=125)
        self.audio.play_arabic(ar_text)

    # ------------------------------------------------------------------ Render C: Interactive Grammar Mindmap
    def _set_mindmap_view(self, view_mode: str) -> None:
        self._mm_view = view_mode
        for m, b in (("chapter", self.btn_mm_chapter), ("overview", self.btn_mm_overview)):
            b.setProperty("active", "true" if m == view_mode else "false")
            b.style().unpolish(b)
            b.style().polish(b)
        self._render_mindmap()

    def _render_mindmap(self) -> None:
        if not self._current:
            return
        for m, b in (("chapter", self.btn_mm_chapter), ("overview", self.btn_mm_overview)):
            b.setProperty("active", "true" if m == self._mm_view else "false")
            b.style().unpolish(b)
            b.style().polish(b)

        if self._mm_view == "overview":
            self.mindmap.set_overview_parts(self._parts, active_part_id=self._current.get("part_id", ""))
            self.lbl_mm_sel_badge.setText("🌳 12")
            self.lbl_mm_sel_text.setText(
                "اُنْقُرْ عَلَى أَيِّ قِسْمٍ مِنَ الأَقْسَامِ الـ ١٢ لِتَصْفِيَةِ أَبْوَابِهِ فَوْرًا!"
                if self.lang == "ar"
                else "Klicke auf einen der 12 Hauptteile in der Mindmap, um direkt zu seinen Kapiteln zu springen!"
            )
            self._last_mm_ar = ""
        else:
            mm = self._current.get("mindmap") or {}
            self.mindmap.set_chapter_mindmap(mm)
            self.lbl_mm_sel_badge.setText("🧠")
            self.lbl_mm_sel_text.setText(
                f"{self._current['title_ar']} — اُنْقُرْ عَلَى أَيِّ عُقْدَةٍ لِقِرَاءَةِ الشَّرْحِ وَسَمَاعِ النُّطْقِ."
                if self.lang == "ar"
                else f"{self._current['title_de']} — Klicke auf einen beliebigen Knoten der Mindmap für Details & natürliche Aussprache."
            )
            self._last_mm_ar = self._current.get("title_ar", "")

    def _on_mindmap_node_selected(self, node: dict[str, Any]) -> None:
        branch = node.get("branch_title", "🧠")
        self.lbl_mm_sel_badge.setText(branch)
        detail = node.get("detail_ar") if self.lang == "ar" else node.get("detail_de")
        self.lbl_mm_sel_text.setText(detail or node.get("ar", ""))
        ar_txt = (node.get("ar") or "").replace("(", "").replace(")", "").split("⟹")[-1].strip()
        self._last_mm_ar = ar_txt
        if ar_txt:
            self.anim.set_speech(ar_txt, node.get("de", ""), speaker="aqil", speaking_ticks=100)
            self.audio.play_arabic(ar_txt)

    def _on_mindmap_part_selected(self, part_id: str) -> None:
        idx = self.cmb_part.findData(part_id)
        if idx >= 0:
            self.cmb_part.setCurrentIndex(idx)
            self._apply_filters()
            if self._filtered:
                self.list_chapters.setCurrentRow(0)
                self.select_chapter(self._filtered[0]["id"])
                self._set_mindmap_view("chapter")

    def _speak_selected_mm_node(self) -> None:
        if self._last_mm_ar:
            self.audio.play_arabic(self._last_mm_ar)

    # ------------------------------------------------------------------ Render D: Interactive Iʿrāb Blocks
    def _render_irab(self) -> None:
        self._clear_layout(self._irab_lay)
        if not self._current:
            return
        ch = self._current

        demo_txt = ch.get("anim_demo_label_ar") if self.lang == "ar" else ch.get("anim_demo_label_de")
        self.lbl_irab_demo.setText(f"🧩 {demo_txt}")

        hint = QLabel(
            "اُنْقُرْ عَلَى أَيِّ بِطَاقَةٍ إِعْرَابِيَّةٍ لِتَمْيِيزِهَا عَلَى المَسْرَحِ وَسَمَاعِ نُطْقِهَا!"
            if self.lang == "ar"
            else "Klicke auf einen beliebigen Iʿrāb-Baustein, um ihn oben auf der Bühne aufleuchten zu lassen und anzuhören:"
        )
        hint.setProperty("class", "muted")
        hint.setWordWrap(True)
        self._irab_lay.addWidget(hint)

        total_h = 56
        blocks = ch.get("irab_blocks", [])
        for idx, b in enumerate(blocks):
            bg_hex, border_hex, text_hex = IRAB_COLORS.get(
                b.get("color_key", "modifier"), IRAB_COLORS["modifier"]
            )
            card = QFrame()
            card.setObjectName(f"IrabCard_{idx}")
            card.setStyleSheet(
                f"QFrame#IrabCard_{idx} {{ background: {bg_hex}; border: 2px solid {border_hex}; border-radius: 14px; }}"
            )
            row = QHBoxLayout(card)
            row.setContentsMargins(14, 10, 14, 10)
            row.setSpacing(12)

            w_lbl = QLabel(b["word_ar"])
            w_lbl.setFont(QFont("Amiri", 20, QFont.Weight.Bold))
            w_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            w_lbl.setStyleSheet(f"color: {text_hex}; border: none; background: transparent;")
            w_lbl.setMinimumWidth(148)

            mid = QVBoxLayout()
            mid.setSpacing(2)
            align_side = Qt.AlignmentFlag.AlignRight if self.lang == "ar" else Qt.AlignmentFlag.AlignLeft
            r_ar = QLabel(b["role_ar"])
            r_ar.setFont(QFont("Amiri", 14, QFont.Weight.Bold))
            r_ar.setAlignment(align_side)
            r_ar.setStyleSheet(f"color: {text_hex}; border: none; background: transparent;")
            r_de = QLabel(b["role_de"])
            r_de.setAlignment(align_side)
            r_de.setStyleSheet("color: #334155; font-size: 12px; font-weight: 600; border: none; background: transparent;")
            mid.addWidget(r_ar)
            mid.addWidget(r_de)

            case_pill = QLabel(f"\u200e{b['case_mark']}\u200e")
            case_pill.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            case_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
            case_pill.setStyleSheet(
                f"background: {border_hex}; color: #FFFFFF; font-weight: 800; font-size: 12px; "
                "padding: 5px 12px; border-radius: 10px; border: none;"
            )

            btn_hi = QPushButton("✨ " + ("تَمْيِيزٌ وَنُطْقٌ" if self.lang == "ar" else "Animieren && Hören"))
            btn_hi.setProperty("class", "secondaryBtn")
            btn_hi.clicked.connect(
                lambda _=False, i=idx, w=b["word_ar"], r=b["role_de"]: self._on_irab_block_clicked(i, w, r)
            )

            row.addWidget(w_lbl)
            row.addLayout(mid, 1)
            row.addWidget(case_pill)
            row.addWidget(btn_hi)

            card.setMinimumHeight(76)
            self._irab_lay.addWidget(card)
            total_h += 88

        self._irab_lay.addStretch(1)
        self._irab_body.setMinimumHeight(total_h)
        self._irab_body.updateGeometry()

    def _on_irab_block_clicked(self, idx: int, word_ar: str, role_de: str) -> None:
        self.anim.highlight_block(idx, burst_ticks=105)
        self.anim.set_speech(word_ar, role_de, speaker="aqil", speaking_ticks=95)
        clean = word_ar.replace("(", "").replace(")", "").split("⟹")[-1].strip()
        if clean:
            self.audio.play_arabic(clean)

    def _trigger_irab_demo(self) -> None:
        self.anim.trigger_rule_demo()
        if self._current and self._current.get("shawahid"):
            first_sh = self._current["shawahid"][0]
            self.anim.set_speech(first_sh["ar"], first_sh["de"], speaker="aqil", speaking_ticks=125)
            self.audio.play_arabic(first_sh["ar"])

    # ------------------------------------------------------------------ Render D: Cloze + Iʿrāb Training (100 %)
    def _render_training(self) -> None:
        self._clear_layout(self._train_lay)
        self._cloze_widgets.clear()
        self._quiz_widgets.clear()
        if not self._current:
            return
        ch = self._current
        total_h = 20

        # Part 1: Alfiyya Verse Cloze
        h1 = QLabel("✍️ " + ("القِسْمُ ١ · إِكْمَالُ بَيْتِ الأَلْفِيَّةِ" if self.lang == "ar" else "Teil 1 · Alfiyya-Vers vervollständigen (Lyrik-Lückentext)"))
        h1.setProperty("class", "h2")
        self._train_lay.addWidget(h1)
        total_h += 32

        for idx, cl in enumerate(ch.get("verse_cloze", [])):
            card = QFrame()
            card.setProperty("class", "card")
            cl_lay = QVBoxLayout(card)
            cl_lay.setContentsMargins(14, 12, 14, 12)
            cl_lay.setSpacing(8)

            v_lbl = QLabel(cl["verse_ar_blank"])
            v_lbl.setFont(QFont("Amiri", 18, QFont.Weight.Bold))
            v_lbl.setWordWrap(True)
            v_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cl_lay.addWidget(v_lbl)

            hint_lbl = QLabel(cl["hint_ar"] if self.lang == "ar" else cl["hint_de"])
            hint_lbl.setProperty("class", "muted")
            hint_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            hint_lbl.setWordWrap(True)
            cl_lay.addWidget(hint_lbl)

            opt_row = QHBoxLayout()
            opt_row.setSpacing(8)
            btns: list[QPushButton] = []
            for opt in cl["options"]:
                b = QPushButton(opt)
                b.setFont(QFont("Amiri", 14, QFont.Weight.Bold))
                b.setProperty("class", "secondaryBtn")
                b.clicked.connect(lambda _=False, i=idx, chosen=opt: self._check_cloze(i, chosen))
                opt_row.addWidget(b, 1)
                btns.append(b)
            cl_lay.addLayout(opt_row)

            # Optional direct Arabic typing input
            type_row = QHBoxLayout()
            inp = QLineEdit()
            inp.setPlaceholderText(tr(self.lang, "l2ClozeTypeHint"))
            btn_chk = QPushButton(tr(self.lang, "l2Check"))
            btn_chk.setProperty("class", "primaryBtn")
            btn_chk.clicked.connect(lambda _=False, i=idx, le=inp: self._check_cloze(i, le.text()))
            type_row.addWidget(inp, 1)
            type_row.addWidget(btn_chk)
            cl_lay.addLayout(type_row)

            fb = QLabel()
            fb.setWordWrap(True)
            cl_lay.addWidget(fb)

            if self._cloze_solved.get(idx):
                full_v = cl["verse_ar_blank"].replace("______", cl["answer"])
                v_lbl.setText(full_v)
                fb.setText("✓ " + ("إِجَابَةٌ صَحِيحَةٌ!" if self.lang == "ar" else f"Richtig! Komplett: {cl['answer']}"))
                fb.setStyleSheet("color: #0F766E; font-weight: 700;")

            self._cloze_widgets.append({"data": cl, "v_lbl": v_lbl, "fb": fb, "btns": btns})
            card.setMinimumHeight(184)
            self._train_lay.addWidget(card)
            total_h += 196

        # Part 2: Iʿrāb & Grammar Mastery Quizzes
        h2 = QLabel("⚖️ " + ("القِسْمُ ٢ · تَدْرِيبَاتُ الإِعْرَابِ وَالقَاعِدَةِ (سُؤَالَانِ)" if self.lang == "ar" else "Teil 2 · Iʿrāb- & Grammatik-Check (2 Aufgaben nach Ibn ʿAqīl)"))
        h2.setProperty("class", "h2")
        self._train_lay.addWidget(h2)
        total_h += 32

        for idx, q in enumerate(ch.get("irab_exercises", [])):
            card = QFrame()
            card.setProperty("class", "card")
            ql = QVBoxLayout(card)
            ql.setContentsMargins(14, 12, 14, 12)
            ql.setSpacing(7)

            pr = QLabel(f"{idx + 1}. " + (q["prompt_ar"] if self.lang == "ar" else q["prompt_de"]))
            pr.setStyleSheet("font-weight: 700; font-size: 13px;")
            pr.setWordWrap(True)
            ql.addWidget(pr)

            btns: list[QPushButton] = []
            for oi, opt in enumerate(q["options"]):
                b = QPushButton(opt.replace("&", "&&"))
                b.setProperty("class", "secondaryBtn")
                b.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
                b.clicked.connect(lambda _=False, qi=idx, opt_i=oi: self._check_quiz(qi, opt_i))
                ql.addWidget(b)
                btns.append(b)

            fb = QLabel()
            fb.setWordWrap(True)
            ql.addWidget(fb)

            if self._quiz_solved.get(idx):
                exp = q["explain_ar"] if self.lang == "ar" else q["explain_de"]
                fb.setText(f"✓ {exp}")
                fb.setStyleSheet("color: #0F766E; font-weight: 700;")

            self._quiz_widgets.append({"data": q, "fb": fb, "btns": btns})
            card.setMinimumHeight(184)
            self._train_lay.addWidget(card)
            total_h += 196

        self._train_lay.addStretch(1)
        self._train_body.setMinimumHeight(total_h)
        self._train_body.updateGeometry()
        self._update_mastery_meter()

    def _check_cloze(self, idx: int, chosen: str) -> None:
        if idx >= len(self._cloze_widgets):
            return
        w = self._cloze_widgets[idx]
        cl = w["data"]
        ok = _norm_ar(chosen) == _norm_ar(cl["answer"])
        if ok:
            self._cloze_solved[idx] = True
            full_v = cl["verse_ar_blank"].replace("______", cl["answer"])
            w["v_lbl"].setText(full_v)
            w["fb"].setText("✓ " + ("أَحْسَنْتَ! أَتْمَمْتَ البَيْتَ بِدِقَّةٍ." if self.lang == "ar" else f"Ausgezeichnet! Vers korrekt ergänzt: {cl['answer']}"))
            w["fb"].setStyleSheet("color: #0F766E; font-weight: 700;")
            self._speak_verse(full_v, cl["hint_de"])
            self._update_mastery_meter()
        else:
            w["fb"].setText("✗ " + ("حَاوِلْ مَرَّةً أُخْرَى — رَاجِعِ البَيْتَ فِي القِسْمِ (أ)." if self.lang == "ar" else "Noch nicht ganz — schau dir den Vers kurz in Tab A an und versuche es erneut."))
            w["fb"].setStyleSheet("color: #B91C1C; font-weight: 600;")

    def _check_quiz(self, qi: int, opt_idx: int) -> None:
        if qi >= len(self._quiz_widgets):
            return
        w = self._quiz_widgets[qi]
        q = w["data"]
        if opt_idx == q["correct_index"]:
            self._quiz_solved[qi] = True
            exp = q["explain_ar"] if self.lang == "ar" else q["explain_de"]
            w["fb"].setText(f"✓ {exp}")
            w["fb"].setStyleSheet("color: #0F766E; font-weight: 700;")
            self.anim.trigger_rule_demo()
            self._update_mastery_meter()
        else:
            w["fb"].setText("✗ " + ("لَيْسَ هٰذَا الصَّوَابَ — جَرِّبْ خِيَارًا آخَرَ!" if self.lang == "ar" else "Nicht ganz — lies kurz Ibn ʿAqīls Merkregel und probiere eine andere Antwort."))
            w["fb"].setStyleSheet("color: #B91C1C; font-weight: 600;")

    def _update_mastery_meter(self) -> None:
        total = len(self._cloze_solved) + len(self._quiz_solved)
        solved = sum(1 for v in self._cloze_solved.values() if v) + sum(1 for v in self._quiz_solved.values() if v)
        pct = int(round((solved / total) * 100)) if total else 0
        self.bar_mastery.setValue(pct)
        self.lbl_meter_pct.setText(f"{pct} %")
        done_now = (total > 0 and solved == total)
        self.banner_100.setVisible(done_now)
        if done_now and self._current:
            self._mark_chapter_completed(self._current["id"])
