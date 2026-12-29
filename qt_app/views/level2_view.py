"""
Tab 6: Bayan Level 2 (Stufe 2) — 100 Animated Arabic Mini-Stories & Text Exercises.
4-step offline-first learning flow per story:
  A. Animation & Words (recycled Level-1 vocabulary + high-frequency modern words)
  B. Listen & Read (sentence-by-sentence & full-story playback + offline mic practice)
  C. Write (handwriting tracing + interactive Arabic word spelling/dictation)
  D. Cloze & 100% Comprehension Check (fill-in-the-blank + 2 comprehension questions)
"""

from __future__ import annotations

import random
import re
from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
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
from qt_app.animation_widget import StoryAnimationWidget
from qt_app.audio_engine import OfflineAudioEngine
from qt_app.i18n import tr
from qt_app.narration import SpeechPacer, WordMarker
from qt_app.widgets import TraceCanvasWidget

DIACRITIC_STRIP_RE = re.compile(r"[\u064B-\u065F\u0670\u0640\s.,!?؟،:؛\"'()]+")


def normalize_arabic(text: str) -> str:
    """Normalize Arabic text for forgiving spelling/cloze checks (ignores Harakat & Alef variants)."""
    cleaned = DIACRITIC_STRIP_RE.sub("", text.strip())
    return (
        cleaned.replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ى", "ي")
        .replace("ة", "ه")
    )


def split_arabic_graphemes(word: str) -> list[str]:
    """Split an Arabic word into base-letter + diacritic clusters for tile spelling."""
    clusters: list[str] = []
    for ch in word.strip():
        if ("\u064b" <= ch <= "\u065f" or ch == "\u0670") and clusters:
            clusters[-1] += ch
        elif not ch.isspace():
            clusters.append(ch)
    return clusters


class Level2View(QWidget):
    """Complete Level-2 module featuring 100 stories, live animations, reading, writing, cloze & 100% check."""

    progress_changed = Signal()

    def __init__(self, store: TemplateStore, audio: OfflineAudioEngine, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"

        self._l2_data: dict[str, Any] = self.store.get_level2_stories()
        self._themes: list[dict[str, Any]] = self._l2_data.get("themes", [])
        self._stories: list[dict[str, Any]] = self._l2_data.get("stories", [])
        self._filtered_stories: list[dict[str, Any]] = list(self._stories)
        self._current_story: dict[str, Any] | None = self._stories[0] if self._stories else None
        self._active_subtab: int = 0

        # Sequential playback timer
        self._seq_timer = SpeechPacer(self.audio, self)
        self._seq_timer.timeout.connect(self._play_next_in_queue)
        self._marker = WordMarker(self.audio, self)
        self._sentence_labels: list[QLabel] = []
        self._play_queue: list[tuple[str, int]] = []
        self._active_sentence_idx: int = -1

        # Writing / dictation state
        self._write_words: list[dict[str, str]] = []
        self._write_idx: int = 0
        self._tile_answer: list[str] = []
        self._tile_buttons: list[QPushButton] = []

        # Cloze & 100% comprehension state
        self._cloze_solved: dict[int, bool] = {}
        self._comp_solved: dict[int, bool] = {}
        self._cloze_widgets: list[dict[str, Any]] = []
        self._comp_widgets: list[dict[str, Any]] = []

        self._build_ui()
        self._populate_theme_filter()
        self._refresh_story_list()
        if self._current_story:
            self.select_story(self._current_story["id"])
        self.set_language("de")

    # ------------------------------------------------------------------ UI Construction
    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(14)

        # ==================== LEFT SIDEBAR: 100 STORIES LIST ====================
        sidebar = QFrame()
        sidebar.setProperty("class", "card")
        sidebar.setFixedWidth(316)
        sb_lay = QVBoxLayout(sidebar)
        sb_lay.setContentsMargins(12, 12, 12, 12)
        sb_lay.setSpacing(8)

        sb_head = QHBoxLayout()
        self.lbl_sb_title = QLabel()
        self.lbl_sb_title.setProperty("class", "h2")
        self.lbl_sb_progress = QLabel("0 / 100 ✓")
        self.lbl_sb_progress.setProperty("class", "badgeTeal")
        sb_head.addWidget(self.lbl_sb_title, 1)
        sb_head.addWidget(self.lbl_sb_progress)
        sb_lay.addLayout(sb_head)

        self.bar_l2_total = QProgressBar()
        self.bar_l2_total.setRange(0, max(1, len(self._stories)))
        self.bar_l2_total.setTextVisible(False)
        sb_lay.addWidget(self.bar_l2_total)

        self.cmb_theme = QComboBox()
        self.cmb_theme.currentIndexChanged.connect(self._apply_filters)
        sb_lay.addWidget(self.cmb_theme)

        self.inp_search = QLineEdit()
        self.inp_search.textChanged.connect(self._apply_filters)
        sb_lay.addWidget(self.inp_search)

        status_row = QHBoxLayout()
        status_row.setSpacing(6)
        self.status_filter = "all"
        self.btn_f_all = QPushButton()
        self.btn_f_open = QPushButton()
        self.btn_f_done = QPushButton()
        for key, btn in (("all", self.btn_f_all), ("open", self.btn_f_open), ("done", self.btn_f_done)):
            btn.setProperty("class", "pillBtn")
            btn.clicked.connect(lambda _=False, k=key: self._set_status_filter(k))
            status_row.addWidget(btn)
        sb_lay.addLayout(status_row)

        self.list_stories = QListWidget()
        self.list_stories.currentRowChanged.connect(self._on_list_row_changed)
        sb_lay.addWidget(self.list_stories, 1)

        root.addWidget(sidebar)

        # ==================== RIGHT STAGE: ANIMATION + 4 LEARNING STEPS ====================
        stage = QWidget()
        st_lay = QVBoxLayout(stage)
        st_lay.setContentsMargins(0, 0, 0, 0)
        st_lay.setSpacing(10)

        # Top control strip (Story number, theme badge, prev/next, play/pause anim, 100% status)
        top_strip = QHBoxLayout()
        top_strip.setSpacing(8)
        self.lbl_story_meta = QLabel()
        self.lbl_story_meta.setProperty("class", "badgeCedar")
        self.lbl_story_status = QLabel()
        self.lbl_story_status.setProperty("class", "badgeNeutral")

        self.btn_anim_toggle = QPushButton()
        self.btn_anim_toggle.setProperty("class", "secondaryBtn")
        self.btn_anim_toggle.clicked.connect(self._toggle_animation)

        self.btn_prev_story = QPushButton()
        self.btn_prev_story.setProperty("class", "secondaryBtn")
        self.btn_prev_story.clicked.connect(lambda: self._step_story(-1))

        self.btn_next_story = QPushButton()
        self.btn_next_story.setProperty("class", "secondaryBtn")
        self.btn_next_story.clicked.connect(lambda: self._step_story(1))

        top_strip.addWidget(self.lbl_story_meta)
        top_strip.addWidget(self.lbl_story_status)
        top_strip.addStretch(1)
        top_strip.addWidget(self.btn_anim_toggle)
        top_strip.addWidget(self.btn_prev_story)
        top_strip.addWidget(self.btn_next_story)
        st_lay.addLayout(top_strip)

        # Live Comic Animation Stage
        self.anim_widget = StoryAnimationWidget()
        self.anim_widget.clicked.connect(self._play_full_story)
        st_lay.addWidget(self.anim_widget)

        # 4 Sub-Tab Pills (A: Wörter, B: Hören & Lesen, C: Schreiben, D: Lückentext & 100%-Check)
        sub_bar = QFrame()
        sub_bar.setObjectName("NavPillBar")
        sub_lay = QHBoxLayout(sub_bar)
        sub_lay.setContentsMargins(4, 4, 4, 4)
        sub_lay.setSpacing(6)
        self.sub_buttons: list[QPushButton] = []
        for idx in range(4):
            btn = QPushButton()
            btn.setProperty("class", "navTab")
            btn.clicked.connect(lambda _=False, i=idx: self._switch_subtab(i))
            sub_lay.addWidget(btn, 1)
            self.sub_buttons.append(btn)
        st_lay.addWidget(sub_bar)

        # Scrollable Sub-Pages Container
        self.sub_stack = QStackedWidget()
        self.sub_stack.addWidget(self._build_words_page())
        self.sub_stack.addWidget(self._build_read_page())
        self.sub_stack.addWidget(self._build_write_page())
        self.sub_stack.addWidget(self._build_cloze_page())
        st_lay.addWidget(self.sub_stack, 1)

        root.addWidget(stage, 1)
        self._switch_subtab(0)

    # ---------- Sub-Page 0: Animation & Words (Stufe 1 + Modern) ----------
    def _build_words_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 4, 6, 8)
        lay.setSpacing(12)

        intro_row = QHBoxLayout()
        self.lbl_words_hint = QLabel()
        self.lbl_words_hint.setProperty("class", "muted")
        self.lbl_words_hint.setWordWrap(True)
        self.btn_play_all_words = QPushButton()
        self.btn_play_all_words.setProperty("class", "primaryBtn")
        self.btn_play_all_words.clicked.connect(self._play_all_story_words)
        intro_row.addWidget(self.lbl_words_hint, 1)
        intro_row.addWidget(self.btn_play_all_words)
        lay.addLayout(intro_row)

        cols = QHBoxLayout()
        cols.setSpacing(12)

        # Card 1: Recycled Level-1 words
        card_l1 = QFrame()
        card_l1.setProperty("class", "card")
        c1_lay = QVBoxLayout(card_l1)
        c1_lay.setContentsMargins(14, 12, 14, 14)
        c1_lay.setSpacing(8)
        self.lbl_l1_head = QLabel()
        self.lbl_l1_head.setProperty("class", "badgeCedar")
        c1_lay.addWidget(self.lbl_l1_head, 0, Qt.AlignmentFlag.AlignLeft)
        self.l1_words_box = QVBoxLayout()
        self.l1_words_box.setSpacing(8)
        c1_lay.addLayout(self.l1_words_box)
        c1_lay.addStretch(1)

        # Card 2: Modern high-frequency words
        card_mod = QFrame()
        card_mod.setProperty("class", "card")
        c2_lay = QVBoxLayout(card_mod)
        c2_lay.setContentsMargins(14, 12, 14, 14)
        c2_lay.setSpacing(8)
        self.lbl_mod_head = QLabel()
        self.lbl_mod_head.setProperty("class", "badgeTeal")
        c2_lay.addWidget(self.lbl_mod_head, 0, Qt.AlignmentFlag.AlignLeft)
        self.mod_words_box = QVBoxLayout()
        self.mod_words_box.setSpacing(8)
        c2_lay.addLayout(self.mod_words_box)
        c2_lay.addStretch(1)

        cols.addWidget(card_l1, 1)
        cols.addWidget(card_mod, 1)
        lay.addLayout(cols)

        # Famous Arabic Proverb Spotlight Card
        prov_card = QFrame()
        prov_card.setProperty("class", "proverbBox")
        pv_lay = QHBoxLayout(prov_card)
        pv_lay.setContentsMargins(14, 10, 14, 10)
        pv_lay.setSpacing(12)
        pv_txt = QVBoxLayout()
        pv_txt.setSpacing(3)
        self.lbl_prov_badge = QLabel()
        self.lbl_prov_badge.setProperty("class", "badgeCedar")
        self.lbl_prov_ar = QLabel()
        self.lbl_prov_ar.setProperty("class", "arabicSentence")
        self.lbl_prov_ar.setWordWrap(True)
        self.lbl_prov_ar.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_prov_de = QLabel()
        self.lbl_prov_de.setProperty("class", "muted")
        self.lbl_prov_de.setWordWrap(True)
        pv_txt.addWidget(self.lbl_prov_badge, 0, Qt.AlignmentFlag.AlignLeft)
        pv_txt.addWidget(self.lbl_prov_ar)
        pv_txt.addWidget(self.lbl_prov_de)
        self.btn_play_proverb = QPushButton()
        self.btn_play_proverb.setProperty("class", "primaryBtn")
        self.btn_play_proverb.clicked.connect(self._play_proverb)
        pv_lay.addLayout(pv_txt, 1)
        pv_lay.addWidget(self.btn_play_proverb, 0, Qt.AlignmentFlag.AlignVCenter)
        lay.addWidget(prov_card)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_read = QPushButton()
        self.btn_go_read.setProperty("class", "tealBtn")
        self.btn_go_read.clicked.connect(lambda: self._switch_subtab(1))
        foot.addWidget(self.btn_go_read)
        lay.addLayout(foot)
        lay.addStretch(1)

        scroll.setWidget(body)
        return scroll

    # ---------- Sub-Page 1: Listen & Read ----------
    def _build_read_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        self._read_body = body
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 4, 6, 8)
        lay.setSpacing(10)

        ctrl = QFrame()
        ctrl.setProperty("class", "softBox")
        ctrl_lay = QHBoxLayout(ctrl)
        ctrl_lay.setContentsMargins(12, 8, 12, 8)
        ctrl_lay.setSpacing(8)

        self.btn_play_story = QPushButton()
        self.btn_play_story.setProperty("class", "primaryBtn")
        self.btn_play_story.clicked.connect(self._play_full_story)

        self.btn_stop_story = QPushButton()
        self.btn_stop_story.setProperty("class", "secondaryBtn")
        self.btn_stop_story.clicked.connect(self._stop_sequence)

        self.chk_show_latin = QCheckBox()
        self.chk_show_latin.setChecked(True)
        self.chk_show_latin.toggled.connect(self._rebuild_sentences_ui)

        self.chk_show_de = QCheckBox()
        self.chk_show_de.setChecked(True)
        self.chk_show_de.toggled.connect(self._rebuild_sentences_ui)

        self.btn_rec_story = QPushButton()
        self.btn_rec_story.setProperty("class", "blueBtn")
        self.btn_rec_story.clicked.connect(self._toggle_record)

        self.btn_play_rec = QPushButton()
        self.btn_play_rec.setProperty("class", "secondaryBtn")
        self.btn_play_rec.setEnabled(False)
        self.btn_play_rec.clicked.connect(self.audio.play_last_recording)
        self.audio.recording_finished.connect(lambda _p: self.btn_play_rec.setEnabled(True))

        ctrl_lay.addWidget(self.btn_play_story)
        ctrl_lay.addWidget(self.btn_stop_story)
        ctrl_lay.addWidget(self.chk_show_latin)
        ctrl_lay.addWidget(self.chk_show_de)
        ctrl_lay.addStretch(1)
        ctrl_lay.addWidget(self.btn_rec_story)
        ctrl_lay.addWidget(self.btn_play_rec)
        lay.addWidget(ctrl)

        self.sentences_container = QVBoxLayout()
        self.sentences_container.setSpacing(10)
        lay.addLayout(self.sentences_container)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_write = QPushButton()
        self.btn_go_write.setProperty("class", "tealBtn")
        self.btn_go_write.clicked.connect(lambda: self._switch_subtab(2))
        foot.addWidget(self.btn_go_write)
        lay.addLayout(foot)
        lay.addStretch(1)

        scroll.setWidget(body)
        return scroll

    # ---------- Sub-Page 2: Write (Tracing + Dictation & Letter Tiles) ----------
    def _build_write_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 4, 6, 8)
        lay.setSpacing(10)

        # Word selector chips strip
        chips_card = QFrame()
        chips_card.setProperty("class", "softBox")
        ch_lay = QVBoxLayout(chips_card)
        ch_lay.setContentsMargins(12, 8, 12, 10)
        ch_lay.setSpacing(6)
        self.lbl_write_pick = QLabel()
        self.lbl_write_pick.setProperty("class", "h3")
        ch_lay.addWidget(self.lbl_write_pick)
        self.write_chips_row = QHBoxLayout()
        self.write_chips_row.setSpacing(6)
        ch_lay.addLayout(self.write_chips_row)
        lay.addWidget(chips_card)

        cols = QHBoxLayout()
        cols.setSpacing(12)

        # Left: TraceCanvasWidget
        trace_card = QFrame()
        trace_card.setProperty("class", "card")
        tc_lay = QVBoxLayout(trace_card)
        tc_lay.setContentsMargins(14, 12, 14, 12)
        tc_lay.setSpacing(8)

        t_head = QHBoxLayout()
        self.lbl_trace_head = QLabel()
        self.lbl_trace_head.setProperty("class", "h3")
        self.btn_trace_listen = QPushButton()
        self.btn_trace_listen.setProperty("class", "secondaryBtn")
        self.btn_trace_listen.clicked.connect(self._listen_write_word)
        self.btn_trace_clear = QPushButton()
        self.btn_trace_clear.setProperty("class", "secondaryBtn")
        t_head.addWidget(self.lbl_trace_head, 1)
        t_head.addWidget(self.btn_trace_listen)
        t_head.addWidget(self.btn_trace_clear)
        tc_lay.addLayout(t_head)

        self.trace_canvas = TraceCanvasWidget()
        self.btn_trace_clear.clicked.connect(self.trace_canvas.clear_canvas)
        tc_lay.addWidget(self.trace_canvas)

        self.lbl_trace_word_meta = QLabel()
        self.lbl_trace_word_meta.setProperty("class", "muted")
        self.lbl_trace_word_meta.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tc_lay.addWidget(self.lbl_trace_word_meta)

        # Right: Dictation & Interactive Arabic Letter Builder (works even without Arabic keyboard!)
        dict_card = QFrame()
        dict_card.setProperty("class", "card")
        dc_lay = QVBoxLayout(dict_card)
        dc_lay.setContentsMargins(14, 12, 14, 12)
        dc_lay.setSpacing(8)

        self.lbl_dict_head = QLabel()
        self.lbl_dict_head.setProperty("class", "h3")
        dc_lay.addWidget(self.lbl_dict_head)

        self.lbl_dict_prompt = QLabel()
        self.lbl_dict_prompt.setProperty("class", "muted")
        self.lbl_dict_prompt.setWordWrap(True)
        dc_lay.addWidget(self.lbl_dict_prompt)

        self.inp_dict = QLineEdit()
        self.inp_dict.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.inp_dict.setFont(QFont("Amiri", 20))
        self.inp_dict.returnPressed.connect(self._check_dictation)
        dc_lay.addWidget(self.inp_dict)

        self.lbl_tiles_hint = QLabel()
        self.lbl_tiles_hint.setProperty("class", "muted")
        dc_lay.addWidget(self.lbl_tiles_hint)

        self.tiles_grid = QGridLayout()
        self.tiles_grid.setSpacing(6)
        dc_lay.addLayout(self.tiles_grid)

        d_btns = QHBoxLayout()
        self.btn_dict_check = QPushButton()
        self.btn_dict_check.setProperty("class", "primaryBtn")
        self.btn_dict_check.clicked.connect(self._check_dictation)

        self.btn_dict_reset = QPushButton()
        self.btn_dict_reset.setProperty("class", "secondaryBtn")
        self.btn_dict_reset.clicked.connect(self._reset_dictation_tiles)

        self.btn_dict_reveal = QPushButton()
        self.btn_dict_reveal.setProperty("class", "secondaryBtn")
        self.btn_dict_reveal.clicked.connect(self._reveal_write_word)

        d_btns.addWidget(self.btn_dict_check)
        d_btns.addWidget(self.btn_dict_reset)
        d_btns.addWidget(self.btn_dict_reveal)
        dc_lay.addLayout(d_btns)

        self.lbl_dict_feedback = QLabel()
        self.lbl_dict_feedback.setWordWrap(True)
        self.lbl_dict_feedback.setProperty("class", "h3")
        dc_lay.addWidget(self.lbl_dict_feedback)
        dc_lay.addStretch(1)

        cols.addWidget(trace_card, 1)
        cols.addWidget(dict_card, 1)
        lay.addLayout(cols)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_cloze = QPushButton()
        self.btn_go_cloze.setProperty("class", "tealBtn")
        self.btn_go_cloze.clicked.connect(lambda: self._switch_subtab(3))
        foot.addWidget(self.btn_go_cloze)
        lay.addLayout(foot)
        lay.addStretch(1)

        scroll.setWidget(body)
        return scroll

    # ---------- Sub-Page 3: Cloze & 100% Comprehension Check ----------
    def _build_cloze_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 4, 6, 8)
        lay.setSpacing(10)

        # Live Comprehension Meter Card
        meter = QFrame()
        meter.setProperty("class", "hintBox")
        m_lay = QVBoxLayout(meter)
        m_lay.setContentsMargins(14, 10, 14, 10)
        m_lay.setSpacing(6)
        m_row = QHBoxLayout()
        self.lbl_meter_title = QLabel()
        self.lbl_meter_title.setProperty("class", "h3")
        self.lbl_meter_pct = QLabel("0 %")
        self.lbl_meter_pct.setProperty("class", "badgeTeal")
        m_row.addWidget(self.lbl_meter_title, 1)
        m_row.addWidget(self.lbl_meter_pct)
        m_lay.addLayout(m_row)
        self.bar_comprehension = QProgressBar()
        self.bar_comprehension.setRange(0, 100)
        self.bar_comprehension.setTextVisible(False)
        m_lay.addWidget(self.bar_comprehension)
        lay.addWidget(meter)

        # Celebration banner (shown at 100%)
        self.banner_100 = QFrame()
        self.banner_100.setObjectName("Banner100")
        self.banner_100.setStyleSheet(
            "QFrame#Banner100 { background-color: #E8F4F2; border: 2px solid #0F766E; border-radius: 14px; }"
        )
        b100_lay = QHBoxLayout(self.banner_100)
        b100_lay.setContentsMargins(14, 10, 14, 10)
        self.lbl_banner_100 = QLabel()
        self.lbl_banner_100.setProperty("class", "h2")
        self.lbl_banner_100.setStyleSheet("color: #0F766E;")
        self.btn_next_after_100 = QPushButton()
        self.btn_next_after_100.setProperty("class", "tealBtn")
        self.btn_next_after_100.clicked.connect(lambda: self._step_story(1))
        b100_lay.addWidget(self.lbl_banner_100, 1)
        b100_lay.addWidget(self.btn_next_after_100)
        self.banner_100.setVisible(False)
        lay.addWidget(self.banner_100)

        # Cloze Section
        self.lbl_cloze_head = QLabel()
        self.lbl_cloze_head.setProperty("class", "h2")
        lay.addWidget(self.lbl_cloze_head)
        self.cloze_container = QVBoxLayout()
        self.cloze_container.setSpacing(8)
        lay.addLayout(self.cloze_container)

        # Comprehension Section
        self.lbl_comp_head = QLabel()
        self.lbl_comp_head.setProperty("class", "h2")
        lay.addWidget(self.lbl_comp_head)
        self.comp_container = QVBoxLayout()
        self.comp_container.setSpacing(8)
        lay.addLayout(self.comp_container)

        lay.addStretch(1)
        scroll.setWidget(body)
        return scroll

    # ------------------------------------------------------------------ Language & Filtering
    def set_language(self, lang: str) -> None:
        self.lang = lang
        is_ar = lang == "ar"

        self.lbl_sb_title.setText(tr(lang, "l2SidebarTitle"))
        self.inp_search.setPlaceholderText(tr(lang, "l2SearchPlaceholder"))
        self.btn_f_all.setText(tr(lang, "l2FilterAll"))
        self.btn_f_open.setText(tr(lang, "l2FilterOpen"))
        self.btn_f_done.setText(tr(lang, "l2FilterDone"))
        self._update_status_filter_styles()

        self.btn_prev_story.setText(tr(lang, "prev"))
        self.btn_next_story.setText(tr(lang, "next"))
        self.btn_anim_toggle.setText(
            tr(lang, "l2AnimPause") if self.anim_widget.is_playing() else tr(lang, "l2AnimPlay")
        )

        sub_keys = ["l2SubWords", "l2SubRead", "l2SubWrite", "l2SubCloze"]
        for btn, key in zip(self.sub_buttons, sub_keys):
            btn.setText(tr(lang, key))

        self.lbl_words_hint.setText(tr(lang, "l2WordsHint"))
        self.btn_play_all_words.setText(tr(lang, "l2PlayAllWords"))
        self.lbl_l1_head.setText(tr(lang, "l2FromLevel1"))
        self.lbl_mod_head.setText(tr(lang, "l2ModernWords"))
        self.lbl_prov_badge.setText(tr(lang, "l2ProverbBadge"))
        self.btn_play_proverb.setText(tr(lang, "l2PlayProverb"))
        self.btn_go_read.setText(tr(lang, "l2GoRead"))
        self.anim_widget.set_language(lang)

        self.btn_play_story.setText(tr(lang, "l2PlayStory"))
        self.btn_stop_story.setText(tr(lang, "l2Stop"))
        self.chk_show_latin.setText(tr(lang, "l2ShowLatin"))
        self.chk_show_de.setText(tr(lang, "l2ShowGerman"))
        self.btn_rec_story.setText(tr(lang, "stopRecord") if self.audio.is_recording else tr(lang, "recordVoice"))
        self.btn_play_rec.setText(tr(lang, "playRec"))
        self.btn_go_write.setText(tr(lang, "l2GoWrite"))

        self.lbl_write_pick.setText(tr(lang, "l2WritePick"))
        self.lbl_trace_head.setText(tr(lang, "l2TraceHead"))
        self.btn_trace_listen.setText(tr(lang, "listenWord"))
        self.btn_trace_clear.setText(tr(lang, "clearCanvas"))
        self.lbl_dict_head.setText(tr(lang, "l2DictHead"))
        self.inp_dict.setPlaceholderText(tr(lang, "l2DictPlaceholder"))
        self.lbl_tiles_hint.setText(tr(lang, "l2TilesHint"))
        self.btn_dict_check.setText(tr(lang, "l2Check"))
        self.btn_dict_reset.setText(tr(lang, "reset"))
        self.btn_dict_reveal.setText(tr(lang, "l2Reveal"))
        self.btn_go_cloze.setText(tr(lang, "l2GoCloze"))

        self.lbl_meter_title.setText(tr(lang, "l2MeterTitle"))
        self.lbl_banner_100.setText(tr(lang, "l2Banner100"))
        self.btn_next_after_100.setText(tr(lang, "l2NextStory"))
        self.lbl_cloze_head.setText(tr(lang, "l2ClozeHead"))
        self.lbl_comp_head.setText(tr(lang, "l2CompHead"))

        self._populate_theme_filter()
        self._refresh_story_list()
        if self._current_story:
            self._render_current_story(preserve_checks=True)
        if is_ar:
            self.inp_dict.setAlignment(Qt.AlignmentFlag.AlignRight)

    def refresh(self) -> None:
        self._l2_data = self.store.get_level2_stories()
        self._themes = self._l2_data.get("themes", [])
        self._stories = self._l2_data.get("stories", [])
        self._populate_theme_filter()
        self._apply_filters()
        if self._current_story:
            self._render_current_story(preserve_checks=True)

    def _populate_theme_filter(self) -> None:
        cur_id = self.cmb_theme.currentData()
        self.cmb_theme.blockSignals(True)
        self.cmb_theme.clear()
        self.cmb_theme.addItem(tr(self.lang, "l2AllThemes"), "")
        for th in self._themes:
            label = th["name_ar"] if self.lang == "ar" else th["name_de"]
            self.cmb_theme.addItem(label, th["id"])
        if cur_id:
            idx = self.cmb_theme.findData(cur_id)
            if idx >= 0:
                self.cmb_theme.setCurrentIndex(idx)
        self.cmb_theme.blockSignals(False)

    def _set_status_filter(self, status: str) -> None:
        self.status_filter = status
        self._update_status_filter_styles()
        self._apply_filters()

    def _update_status_filter_styles(self) -> None:
        for key, btn in (("all", self.btn_f_all), ("open", self.btn_f_open), ("done", self.btn_f_done)):
            btn.setProperty("active", "true" if self.status_filter == key else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _completed_set(self) -> set[str]:
        return set(self.store.get_progress().get("completed_stories", []))

    def _apply_filters(self) -> None:
        theme_id = self.cmb_theme.currentData() or ""
        query = self.inp_search.text().strip().lower()
        done_ids = self._completed_set()

        out: list[dict[str, Any]] = []
        for s in self._stories:
            if theme_id and s["theme_id"] != theme_id:
                continue
            is_done = s["id"] in done_ids
            if self.status_filter == "open" and is_done:
                continue
            if self.status_filter == "done" and not is_done:
                continue
            if query:
                hay = f"{s['number']} {s['title_ar']} {s['title_de']} {s['theme_de']}".lower()
                if query not in hay:
                    continue
            out.append(s)

        self._filtered_stories = out
        self._refresh_story_list()

    def _refresh_story_list(self) -> None:
        done_ids = self._completed_set()
        total = len(self._stories)
        done_count = len(done_ids)
        self.lbl_sb_progress.setText(f"{done_count} / {total} ✓")
        self.bar_l2_total.setMaximum(max(1, total))
        self.bar_l2_total.setValue(done_count)

        cur_id = self._current_story["id"] if self._current_story else ""
        self.list_stories.blockSignals(True)
        self.list_stories.clear()
        sel_row = -1
        for row, s in enumerate(self._filtered_stories):
            mark = " ✓" if s["id"] in done_ids else ""
            if self.lang == "ar":
                txt = f"{s['number']:02d}. {s['title_ar']}{mark}"
            else:
                txt = f"{s['number']:02d}. {s['title_de']} · {s['title_ar']}{mark}"
            item = QListWidgetItem(txt)
            item.setData(Qt.ItemDataRole.UserRole, s["id"])
            self.list_stories.addItem(item)
            if s["id"] == cur_id:
                sel_row = row
        if sel_row >= 0:
            self.list_stories.setCurrentRow(sel_row)
        self.list_stories.blockSignals(False)

    def _on_list_row_changed(self, row: int) -> None:
        if 0 <= row < len(self._filtered_stories):
            self.select_story(self._filtered_stories[row]["id"])

    def _step_story(self, delta: int) -> None:
        if not self._filtered_stories or not self._current_story:
            return
        ids = [s["id"] for s in self._filtered_stories]
        cur = ids.index(self._current_story["id"]) if self._current_story["id"] in ids else 0
        nxt = (cur + delta) % len(ids)
        self.select_story(ids[nxt])
        self._switch_subtab(0)

    def _switch_subtab(self, idx: int) -> None:
        self._stop_sequence()
        self._active_subtab = idx
        self.sub_stack.setCurrentIndex(idx)
        for i, btn in enumerate(self.sub_buttons):
            btn.setProperty("active", "true" if i == idx else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _toggle_animation(self) -> None:
        playing = self.anim_widget.toggle_play()
        self.btn_anim_toggle.setText(tr(self.lang, "l2AnimPause") if playing else tr(self.lang, "l2AnimPlay"))

    # ------------------------------------------------------------------ Story Rendering
    def select_story(self, story_id: str) -> None:
        self._stop_sequence()
        found = next((s for s in self._stories if s["id"] == story_id), None)
        if not found:
            return
        self._current_story = found
        self._cloze_solved = {}
        self._comp_solved = {}
        self._write_idx = 0
        self._render_current_story(preserve_checks=False)
        self._refresh_story_list()

    def _render_current_story(self, preserve_checks: bool) -> None:
        s = self._current_story
        if not s:
            return
        done = s["id"] in self._completed_set()
        theme_label = s["theme_ar"] if self.lang == "ar" else s["theme_de"]
        self.lbl_story_meta.setText(f"#{s['number']:02d} · {theme_label} · {s['difficulty']}")
        self.lbl_story_status.setText(
            tr(self.lang, "l2StatusDone") if done else tr(self.lang, "l2StatusOpen")
        )
        self.lbl_story_status.setProperty("class", "badgeTeal" if done else "badgeNeutral")
        self.lbl_story_status.style().unpolish(self.lbl_story_status)
        self.lbl_story_status.style().polish(self.lbl_story_status)

        subtitle = theme_label if self.lang == "ar" else s["title_de"]
        self.anim_widget.set_cast(s.get("cast"))
        self.anim_widget.set_scene(
            s["animation_scene"],
            s["title_ar"],
            subtitle,
            f"#{s['number']:02d} · {s['difficulty']}",
        )
        # Show first dialogue turn in the comic speech bubble right away so the comic feels alive!
        sents = s.get("sentences", [])
        if sents:
            t0 = sents[0]
            self.anim_widget.set_comic_turn(
                side=t0.get("side", "left"),
                speaker_ar=t0.get("speaker_ar", ""),
                speaker_de=t0.get("speaker_de", ""),
                text_ar=t0["ar"],
                text_de=t0.get("de", ""),
                emotion=t0.get("emotion", "wave"),
                is_proverb=bool(t0.get("is_proverb", False)),
                speaking_ticks=0,
            )

        prov = s.get("proverb") or {}
        self.lbl_prov_ar.setText(prov.get("ar", ""))
        self.lbl_prov_de.setText(
            prov.get("latin", "") if self.lang == "ar" else f"{prov.get('de', '')}  ·  ({prov.get('latin', '')})"
        )

        self._rebuild_words_ui()
        self._rebuild_sentences_ui()
        self._rebuild_write_ui()
        self._rebuild_cloze_and_comp_ui()

    def _play_proverb(self) -> None:
        s = self._current_story
        if not s:
            return
        prov = s.get("proverb") or {}
        if not prov.get("ar"):
            return
        cast_a = (s.get("cast") or {}).get("a") or {"ar": "الحَكِيم", "de": "Weisheit"}
        self.anim_widget.set_comic_turn(
            side="left",
            speaker_ar=cast_a.get("ar", ""),
            speaker_de=cast_a.get("de", ""),
            text_ar=prov["ar"],
            text_de=prov.get("de", ""),
            emotion="wise",
            is_proverb=True,
            speaking_ticks=120,
        )
        self.audio.play_arabic(prov["ar"])

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.hide()
                w.setParent(None)
                w.deleteLater()
            elif item.layout() is not None:
                self._clear_layout(item.layout())

    def _speak_and_pulse(self, text_ar: str) -> None:
        self.anim_widget.trigger_audio_pulse(text_ar)
        self.audio.play_arabic(text_ar)

    # ---------- Words Tab ----------
    def _rebuild_words_ui(self) -> None:
        s = self._current_story
        if not s:
            return
        self._clear_layout(self.l1_words_box)
        self._clear_layout(self.mod_words_box)

        for target_layout, word_list in (
            (self.l1_words_box, s.get("level1_words", [])),
            (self.mod_words_box, s.get("modern_words", [])),
        ):
            for w in word_list:
                btn = QPushButton()
                btn.setProperty("class", "vowelTile")
                btn.setMinimumHeight(54)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                if self.lang == "ar":
                    btn.setText(f"🔊   {w['ar']}   ·   {w['latin']}")
                else:
                    btn.setText(f"🔊   {w['ar']}   —   {w['de']}  ({w['latin']})")
                btn.setFont(QFont("Amiri", 15))
                btn.clicked.connect(lambda _=False, ar=w["ar"]: self._speak_and_pulse(ar))
                target_layout.addWidget(btn)

    def _play_all_story_words(self) -> None:
        s = self._current_story
        if not s:
            return
        self._stop_sequence()
        words = s.get("level1_words", []) + s.get("modern_words", [])
        self._play_queue = [(w["ar"], -1) for w in words]
        self._play_next_in_queue()
        if self._play_queue:
            self._seq_timer.start()

    # ---------- Read & Listen Tab (6-Turn Comic Dialogue) ----------
    def _rebuild_sentences_ui(self) -> None:
        s = self._current_story
        if not s:
            return
        self._clear_layout(self.sentences_container)
        self._sentence_labels = []
        show_latin = self.chk_show_latin.isChecked()
        show_de = self.chk_show_de.isChecked()

        for idx, sent in enumerate(s.get("sentences", [])):
            is_active = idx == self._active_sentence_idx
            is_prov = bool(sent.get("is_proverb", False))
            side = sent.get("side", "left")

            card = QFrame()
            card.setProperty(
                "class",
                "hintBox" if is_active else ("proverbBox" if is_prov else "card"),
            )
            min_h = 84 + (20 if show_latin else 0) + (24 if (show_de and self.lang != "ar") else 0)
            card.setMinimumHeight(min_h)
            card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
            c_lay = QHBoxLayout(card)
            left_pad = 36 if side == "right" else 14
            right_pad = 36 if side == "left" else 14
            c_lay.setContentsMargins(left_pad, 10, right_pad, 10)
            c_lay.setSpacing(12)

            btn_listen = QPushButton(f"🔊 {idx + 1}")
            btn_listen.setProperty("class", "primaryBtn" if (is_active or is_prov) else "secondaryBtn")
            btn_listen.setFixedWidth(68)
            btn_listen.clicked.connect(lambda _=False, ar=sent["ar"], i=idx: self._play_single_sentence(ar, i))
            c_lay.addWidget(btn_listen, 0, Qt.AlignmentFlag.AlignVCenter)

            txt_col = QVBoxLayout()
            txt_col.setSpacing(3)

            sp_ar = sent.get("speaker_ar", "")
            sp_de = sent.get("speaker_de", "")
            if sp_ar or sp_de:
                sp_label = sp_ar if self.lang == "ar" else f"{sp_de} ({sp_ar})"
                if is_prov:
                    sp_label += "  ·  ★ المَثَلُ المَشْهُور" if self.lang == "ar" else "  ·  ★ Berühmter Spruch"
                lbl_sp = QLabel(sp_label)
                lbl_sp.setProperty("class", "badgeCedar" if (side == "left" or is_prov) else "badgeTeal")
                txt_col.addWidget(lbl_sp, 0, Qt.AlignmentFlag.AlignLeft)

            lbl_ar = QLabel(sent["ar"])
            lbl_ar.setProperty("class", "arabicSentence")
            lbl_ar.setWordWrap(True)
            lbl_ar.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            txt_col.addWidget(lbl_ar)
            self._sentence_labels.append(lbl_ar)

            if show_latin:
                lbl_lat = QLabel(sent["latin"])
                lbl_lat.setProperty("class", "muted")
                lbl_lat.setWordWrap(True)
                txt_col.addWidget(lbl_lat)

            if show_de and self.lang != "ar":
                lbl_de = QLabel(sent["de"])
                lbl_de.setProperty("class", "h3")
                lbl_de.setWordWrap(True)
                txt_col.addWidget(lbl_de)

            c_lay.addLayout(txt_col, 1)
            self.sentences_container.addWidget(card)

        n_cards = len(s.get("sentences", []))
        card_h = 104 + (20 if show_latin else 0) + (24 if (show_de and self.lang != "ar") else 0)
        self._read_body.setMinimumHeight(130 + n_cards * (card_h + 12))
        self._read_body.updateGeometry()

    def _activate_comic_turn_on_stage(self, idx: int) -> None:
        s = self._current_story
        if not s:
            return
        sents = s.get("sentences", [])
        if 0 <= idx < len(sents):
            turn = sents[idx]
            self.anim_widget.set_comic_turn(
                side=turn.get("side", "left"),
                speaker_ar=turn.get("speaker_ar", ""),
                speaker_de=turn.get("speaker_de", ""),
                text_ar=turn["ar"],
                text_de=turn.get("de", ""),
                emotion=turn.get("emotion", "smile"),
                is_proverb=bool(turn.get("is_proverb", False)),
                speaking_ticks=125,
            )

    def _play_single_sentence(self, text_ar: str, idx: int) -> None:
        self._stop_sequence()
        self._active_sentence_idx = idx
        self._rebuild_sentences_ui()
        self._activate_comic_turn_on_stage(idx)
        self.audio.play_arabic(text_ar)
        self._marker.follow(self._sentence_labels[idx], text_ar)

    def _play_full_story(self) -> None:
        s = self._current_story
        if not s:
            return
        self._stop_sequence()
        self._play_queue = [(sent["ar"], i) for i, sent in enumerate(s.get("sentences", []))]
        self._play_next_in_queue()
        if self._play_queue:
            self._seq_timer.start()

    def _play_next_in_queue(self) -> None:
        if not self._play_queue:
            self._stop_sequence()
            return
        text_ar, sent_idx = self._play_queue.pop(0)
        self._active_sentence_idx = sent_idx
        if sent_idx >= 0:
            self._rebuild_sentences_ui()
            self._activate_comic_turn_on_stage(sent_idx)
            self.audio.play_arabic(text_ar)
            self._marker.follow(self._sentence_labels[sent_idx], text_ar)
        else:
            self._speak_and_pulse(text_ar)
        if not self._play_queue:
            self._seq_timer.stop()

    def _stop_sequence(self) -> None:
        self._seq_timer.stop()
        self._marker.stop()
        self._play_queue.clear()
        if self._active_sentence_idx != -1:
            self._active_sentence_idx = -1
            if self._current_story:
                self._rebuild_sentences_ui()

    def _toggle_record(self) -> None:
        rec = self.audio.toggle_recording()
        self.btn_rec_story.setProperty("recording", "true" if rec else "false")
        self.btn_rec_story.setText(tr(self.lang, "stopRecord") if rec else tr(self.lang, "recordVoice"))
        self.btn_rec_story.style().unpolish(self.btn_rec_story)
        self.btn_rec_story.style().polish(self.btn_rec_story)

    # ---------- Write Tab (Tracing + Dictation & Arabic Letter Tiles) ----------
    def _rebuild_write_ui(self) -> None:
        s = self._current_story
        if not s:
            return
        self._write_words = s.get("level1_words", []) + s.get("modern_words", [])
        if self._write_idx >= len(self._write_words):
            self._write_idx = 0

        self._clear_layout(self.write_chips_row)
        for i, w in enumerate(self._write_words):
            chip = QPushButton(f"{w['ar']} ({w['de']})" if self.lang != "ar" else w["ar"])
            chip.setProperty("class", "pillBtn")
            chip.setProperty("active", "true" if i == self._write_idx else "false")
            chip.clicked.connect(lambda _=False, idx=i: self._select_write_word(idx))
            self.write_chips_row.addWidget(chip)
        self.write_chips_row.addStretch(1)

        if self._write_words:
            self._load_active_write_word()

    def _select_write_word(self, idx: int) -> None:
        self._write_idx = idx
        self._rebuild_write_ui()

    def _load_active_write_word(self) -> None:
        w = self._write_words[self._write_idx]
        self.trace_canvas.set_letter(w["ar"])
        self.lbl_trace_word_meta.setText(
            f"{w['ar']}  ·  {w['latin']}  ·  {w['de']}" if self.lang != "ar" else f"{w['ar']}  ·  {w['latin']}"
        )
        if self.lang == "ar":
            self.lbl_dict_prompt.setText(f"اكتب الكلمة التالية أو ركّب حروفها: ({w['latin']})")
        else:
            self.lbl_dict_prompt.setText(f"Bedeutung: «{w['de']}» ({w['latin']}) — tippe das Wort oder klicke die Buchstaben-Bausteine:")
        self.inp_dict.clear()
        self.lbl_dict_feedback.clear()
        self._build_dictation_tiles(w["ar"])

    def _build_dictation_tiles(self, word_ar: str) -> None:
        self._clear_layout(self.tiles_grid)
        self._tile_answer.clear()
        self._tile_buttons.clear()

        clusters = split_arabic_graphemes(word_ar)
        rng = random.Random(f"tiles_{word_ar}")
        shuffled = list(clusters)
        if len(shuffled) > 1:
            rng.shuffle(shuffled)
            if shuffled == clusters:
                shuffled.reverse()

        cols = max(3, min(6, len(shuffled)))
        for idx, cluster in enumerate(shuffled):
            btn = QPushButton(cluster)
            btn.setProperty("class", "letterChip")
            btn.setFont(QFont("Amiri", 20))
            btn.setMinimumHeight(46)
            btn.clicked.connect(lambda _=False, b=btn, c=cluster: self._on_tile_clicked(b, c))
            self.tiles_grid.addWidget(btn, idx // cols, idx % cols)
            self._tile_buttons.append(btn)

    def _on_tile_clicked(self, btn: QPushButton, cluster: str) -> None:
        btn.setEnabled(False)
        self._tile_answer.append(cluster)
        self.inp_dict.setText("".join(self._tile_answer))

    def _reset_dictation_tiles(self) -> None:
        self._tile_answer.clear()
        self.inp_dict.clear()
        self.lbl_dict_feedback.clear()
        for btn in self._tile_buttons:
            btn.setEnabled(True)

    def _listen_write_word(self) -> None:
        if self._write_words:
            self._speak_and_pulse(self._write_words[self._write_idx]["ar"])

    def _reveal_write_word(self) -> None:
        if not self._write_words:
            return
        w = self._write_words[self._write_idx]
        self.inp_dict.setText(w["ar"])
        self._speak_and_pulse(w["ar"])

    def _check_dictation(self) -> None:
        if not self._write_words:
            return
        w = self._write_words[self._write_idx]
        typed = self.inp_dict.text().strip()
        if not typed:
            return
        if normalize_arabic(typed) == normalize_arabic(w["ar"]):
            self.lbl_dict_feedback.setStyleSheet("color: #0F766E;")
            self.lbl_dict_feedback.setText(
                f"✓ أحسنت! الكلمة الصحيحة: {w['ar']}"
                if self.lang == "ar"
                else f"✓ Perfekt geschrieben: {w['ar']} ({w['de']})!"
            )
            self._speak_and_pulse(w["ar"])
        else:
            self.lbl_dict_feedback.setStyleSheet("color: #B91C1C;")
            self.lbl_dict_feedback.setText(
                "✗ حاول مرّة أخرى أو اضغط «إظهار»."
                if self.lang == "ar"
                else "✗ Fast! Versuche es noch einmal oder klicke auf «Lösung zeigen»."
            )

    # ---------- Cloze & 100% Comprehension Tab ----------
    def _rebuild_cloze_and_comp_ui(self) -> None:
        s = self._current_story
        if not s:
            return
        self._clear_layout(self.cloze_container)
        self._clear_layout(self.comp_container)
        self._cloze_widgets.clear()
        self._comp_widgets.clear()

        # Cloze exercises
        for idx, cl in enumerate(s.get("cloze_exercises", [])):
            card = QFrame()
            card.setProperty("class", "card")
            c_lay = QVBoxLayout(card)
            c_lay.setContentsMargins(14, 12, 14, 12)
            c_lay.setSpacing(8)

            solved = self._cloze_solved.get(idx, False)
            display_ar = (
                cl["sentence_ar_blank"].replace("______", cl["answer"])
                if solved
                else cl["sentence_ar_blank"]
            )
            lbl_sent = QLabel(display_ar)
            lbl_sent.setProperty("class", "arabicSentence")
            lbl_sent.setWordWrap(True)
            lbl_sent.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            c_lay.addWidget(lbl_sent)

            if self.lang != "ar":
                lbl_de = QLabel(cl["sentence_de"])
                lbl_de.setProperty("class", "muted")
                lbl_de.setWordWrap(True)
                c_lay.addWidget(lbl_de)

            opts_row = QHBoxLayout()
            opts_row.setSpacing(8)
            opt_btns: list[QPushButton] = []
            for opt in cl["options"]:
                ob = QPushButton(opt)
                ob.setProperty("class", "quizOption")
                ob.setFont(QFont("Amiri", 16))
                if solved and opt == cl["answer"]:
                    ob.setProperty("state", "correct")
                ob.clicked.connect(
                    lambda _=False, ci=idx, chosen=opt, b=ob: self._answer_cloze(ci, chosen, b)
                )
                opts_row.addWidget(ob, 1)
                opt_btns.append(ob)
            c_lay.addLayout(opts_row)

            # Optional direct typing input for extra writing practice
            type_row = QHBoxLayout()
            type_row.setSpacing(6)
            inp = QLineEdit()
            inp.setAlignment(Qt.AlignmentFlag.AlignRight)
            inp.setPlaceholderText(tr(self.lang, "l2ClozeTypeHint"))
            inp.setFont(QFont("Amiri", 15))
            btn_chk = QPushButton(tr(self.lang, "l2Check"))
            btn_chk.setProperty("class", "secondaryBtn")
            inp.returnPressed.connect(lambda ci=idx, le=inp: self._answer_cloze_typed(ci, le))
            btn_chk.clicked.connect(lambda _=False, ci=idx, le=inp: self._answer_cloze_typed(ci, le))
            type_row.addWidget(inp, 1)
            type_row.addWidget(btn_chk)
            c_lay.addLayout(type_row)

            lbl_fb = QLabel("✓" if solved else "")
            lbl_fb.setProperty("class", "h3")
            if solved:
                lbl_fb.setStyleSheet("color: #0F766E;")
            c_lay.addWidget(lbl_fb)

            self._cloze_widgets.append(
                {
                    "cloze": cl,
                    "lbl_sent": lbl_sent,
                    "buttons": opt_btns,
                    "lbl_fb": lbl_fb,
                }
            )
            self.cloze_container.addWidget(card)

        # Comprehension questions
        for idx, q in enumerate(s.get("comprehension", [])):
            card = QFrame()
            card.setProperty("class", "card")
            c_lay = QVBoxLayout(card)
            c_lay.setContentsMargins(14, 12, 14, 12)
            c_lay.setSpacing(8)

            q_text = q["question_ar"] if self.lang == "ar" else f"{idx + 1}. {q['question_de']}   ({q['question_ar']})"
            lbl_q = QLabel(q_text)
            lbl_q.setProperty("class", "h3")
            lbl_q.setWordWrap(True)
            c_lay.addWidget(lbl_q)

            opts = q["options_ar"] if self.lang == "ar" else q["options_de"]
            solved = self._comp_solved.get(idx, False)
            row = QHBoxLayout()
            row.setSpacing(8)
            q_btns: list[QPushButton] = []
            for oi, opt_text in enumerate(opts):
                display = opt_text if self.lang == "ar" else f"{opt_text} ({q['options_ar'][oi]})"
                ob = QPushButton(display)
                ob.setProperty("class", "quizOption")
                if solved and oi == q["correct_index"]:
                    ob.setProperty("state", "correct")
                ob.clicked.connect(lambda _=False, qi=idx, oidx=oi, b=ob: self._answer_comp(qi, oidx, b))
                row.addWidget(ob, 1)
                q_btns.append(ob)
            c_lay.addLayout(row)

            lbl_fb = QLabel("✓" if solved else "")
            lbl_fb.setProperty("class", "h3")
            if solved:
                lbl_fb.setStyleSheet("color: #0F766E;")
            c_lay.addWidget(lbl_fb)

            self._comp_widgets.append({"q": q, "buttons": q_btns, "lbl_fb": lbl_fb})
            self.comp_container.addWidget(card)

        self._update_comprehension_meter()

    def _answer_cloze(self, cloze_idx: int, chosen: str, btn: QPushButton) -> None:
        item = self._cloze_widgets[cloze_idx]
        cl = item["cloze"]
        is_ok = normalize_arabic(chosen) == normalize_arabic(cl["answer"])
        for b in item["buttons"]:
            b.setProperty("state", "")
            b.style().unpolish(b)
            b.style().polish(b)
        btn.setProperty("state", "correct" if is_ok else "wrong")
        btn.style().unpolish(btn)
        btn.style().polish(btn)

        if is_ok:
            self._cloze_solved[cloze_idx] = True
            full_sent = cl["sentence_ar_blank"].replace("______", cl["answer"])
            item["lbl_sent"].setText(full_sent)
            item["lbl_fb"].setStyleSheet("color: #0F766E;")
            item["lbl_fb"].setText(
                f"✓ صحيح: {cl['answer']}" if self.lang == "ar" else f"✓ Richtig ergänzt: {cl['answer']}"
            )
            self._speak_and_pulse(full_sent)
            self._update_comprehension_meter()
        else:
            item["lbl_fb"].setStyleSheet("color: #B91C1C;")
            item["lbl_fb"].setText(
                "✗ ليست الكلمة المناسبة — جرّب خيارًا آخر."
                if self.lang == "ar"
                else "✗ Noch nicht ganz — probiere eine andere Lücke."
            )

    def _answer_cloze_typed(self, cloze_idx: int, line_edit: QLineEdit) -> None:
        typed = line_edit.text().strip()
        if not typed:
            return
        item = self._cloze_widgets[cloze_idx]
        cl = item["cloze"]
        if normalize_arabic(typed) == normalize_arabic(cl["answer"]):
            for b in item["buttons"]:
                if normalize_arabic(b.text()) == normalize_arabic(cl["answer"]):
                    self._answer_cloze(cloze_idx, cl["answer"], b)
                    return
            self._cloze_solved[cloze_idx] = True
            self._update_comprehension_meter()
        else:
            item["lbl_fb"].setStyleSheet("color: #B91C1C;")
            item["lbl_fb"].setText(
                "✗ جرّب مرّة أخرى أو اختر من الأزرار."
                if self.lang == "ar"
                else "✗ Nicht ganz — versuche es erneut oder klicke eine Option."
            )

    def _answer_comp(self, q_idx: int, option_idx: int, btn: QPushButton) -> None:
        item = self._comp_widgets[q_idx]
        q = item["q"]
        is_ok = option_idx == q["correct_index"]
        for b in item["buttons"]:
            b.setProperty("state", "")
            b.style().unpolish(b)
            b.style().polish(b)
        btn.setProperty("state", "correct" if is_ok else "wrong")
        btn.style().unpolish(btn)
        btn.style().polish(btn)

        if is_ok:
            self._comp_solved[q_idx] = True
            item["lbl_fb"].setStyleSheet("color: #0F766E;")
            item["lbl_fb"].setText("✓ إجابة صحيحة!" if self.lang == "ar" else "✓ Richtig verstanden!")
            self._speak_and_pulse(q["options_ar"][option_idx])
            self._update_comprehension_meter()
        else:
            item["lbl_fb"].setStyleSheet("color: #B91C1C;")
            item["lbl_fb"].setText(
                "✗ راجع النصّ وجرّب مرّة أخرى."
                if self.lang == "ar"
                else "✗ Schau noch einmal kurz in den Text und probiere es erneut."
            )

    def _update_comprehension_meter(self) -> None:
        s = self._current_story
        if not s:
            return
        total = len(s.get("cloze_exercises", [])) + len(s.get("comprehension", []))
        solved = sum(1 for v in self._cloze_solved.values() if v) + sum(
            1 for v in self._comp_solved.values() if v
        )
        already_done = s["id"] in self._completed_set()
        pct = 100 if (already_done and solved == 0) else (int(round(100 * solved / total)) if total else 0)
        self.bar_comprehension.setValue(pct)
        self.lbl_meter_pct.setText(f"{pct} %")

        is_complete = (total > 0 and solved >= total) or already_done
        self.banner_100.setVisible(is_complete)

        if total > 0 and solved >= total and not already_done:
            self._mark_story_completed(s["id"])

    def _mark_story_completed(self, story_id: str) -> None:
        prog = self.store.get_progress()
        done = set(prog.get("completed_stories", []))
        done.add(story_id)
        self.store.save_progress(
            ProgressUpdateRequest(
                mastered_letters=prog.get("mastered_letters", []),
                mastered_words=prog.get("mastered_words", []),
                completed_stories=sorted(done),
                quiz_correct=prog.get("quiz_correct", 0),
                quiz_total=prog.get("quiz_total", 0),
            )
        )
        self.lbl_story_status.setText(tr(self.lang, "l2StatusDone"))
        self.lbl_story_status.setProperty("class", "badgeTeal")
        self.lbl_story_status.style().unpolish(self.lbl_story_status)
        self.lbl_story_status.style().polish(self.lbl_story_status)
        self._refresh_story_list()
        self.progress_changed.emit()
