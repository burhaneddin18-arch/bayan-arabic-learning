"""
Tab 7: Bayan Level B (Stufe B · Grammatik & Mullah Nasreddin Anekdoten).
30 authentic vocalized Mullah Nasreddin (جُحَا) anecdotes across 6 progressive grammar lessons:
  A. Anekdote & Animation (Listen & Read with grammar tags + witty moral)
  B. Langsame Grammatik (Step-by-step explanation, golden rule & 4 clickable local-audio examples)
  C. Grammatik-Übungen (3 interactive grammar exercises with instant rule explanations)
  D. Textverständnis & 100 %-Check (Cloze + 2 comprehension questions persisted in progress.json)
"""

from __future__ import annotations

import re
from typing import Any

from PySide6.QtCore import Qt, Signal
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
from qt_app.narration import SpeechPacer, WordMarker
from qt_app.nasreddin_animation import NasreddinAnimationWidget

DIACRITIC_STRIP_RE = re.compile(r"[\u064B-\u065F\u0670\u0640\s.,!?؟،:؛\"'()«»]+")


def _norm_ar(text: str) -> str:
    s = DIACRITIC_STRIP_RE.sub("", (text or "").strip())
    return s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")


class LevelBView(QWidget):
    """Level B module: Slow Arabic Grammar + 30 Mullah Nasreddin anecdotes with dedicated animation."""

    progress_changed = Signal()

    def __init__(self, store: TemplateStore, audio: OfflineAudioEngine, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"

        self._data: dict[str, Any] = self.store.get_levelb_nasreddin()
        self._units: list[dict[str, Any]] = self._data.get("units", [])
        self._anecdotes: list[dict[str, Any]] = self._data.get("anecdotes", [])
        self._filtered: list[dict[str, Any]] = list(self._anecdotes)
        self._current: dict[str, Any] | None = self._anecdotes[0] if self._anecdotes else None
        self._active_subtab: int = 0

        self._seq_timer = SpeechPacer(self.audio, self)
        self._seq_timer.timeout.connect(self._play_next_in_queue)
        self._marker = WordMarker(self.audio, self)
        self._sentence_labels: list[QLabel] = []
        self._play_queue: list[tuple[str, int]] = []
        self._active_sentence_idx: int = -1

        self._gram_solved: dict[int, bool] = {}
        self._cloze_solved: dict[int, bool] = {}
        self._comp_solved: dict[int, bool] = {}
        self._gram_widgets: list[dict[str, Any]] = []
        self._cloze_widgets: list[dict[str, Any]] = []
        self._comp_widgets: list[dict[str, Any]] = []

        self._build_ui()
        self._populate_unit_filter()
        self._refresh_list()
        if self._current:
            self.select_anecdote(self._current["id"])
        self.set_language("de")

    # ------------------------------------------------------------------ UI Build
    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(14)

        # ==================== LEFT SIDEBAR ====================
        sidebar = QFrame()
        sidebar.setProperty("class", "card")
        sidebar.setFixedWidth(316)
        sb_lay = QVBoxLayout(sidebar)
        sb_lay.setContentsMargins(12, 12, 12, 12)
        sb_lay.setSpacing(8)

        sb_head = QHBoxLayout()
        self.lbl_sb_title = QLabel()
        self.lbl_sb_title.setProperty("class", "h2")
        self.lbl_sb_prog = QLabel("0 / 30 ✓")
        self.lbl_sb_prog.setProperty("class", "badgeTeal")
        sb_head.addWidget(self.lbl_sb_title, 1)
        sb_head.addWidget(self.lbl_sb_prog)
        sb_lay.addLayout(sb_head)

        self.bar_total = QProgressBar()
        self.bar_total.setRange(0, max(1, len(self._anecdotes)))
        self.bar_total.setTextVisible(False)
        sb_lay.addWidget(self.bar_total)

        self.cmb_unit = QComboBox()
        self.cmb_unit.currentIndexChanged.connect(self._apply_filters)
        sb_lay.addWidget(self.cmb_unit)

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

        self.list_anecdotes = QListWidget()
        self.list_anecdotes.currentRowChanged.connect(self._on_list_row_changed)
        sb_lay.addWidget(self.list_anecdotes, 1)
        root.addWidget(sidebar)

        # ==================== RIGHT STAGE ====================
        stage = QWidget()
        st_lay = QVBoxLayout(stage)
        st_lay.setContentsMargins(0, 0, 0, 0)
        st_lay.setSpacing(10)

        top_strip = QHBoxLayout()
        top_strip.setSpacing(8)
        self.lbl_meta = QLabel()
        self.lbl_meta.setProperty("class", "badgeCedar")
        self.lbl_status = QLabel()
        self.lbl_status.setProperty("class", "badgeNeutral")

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
        top_strip.addWidget(self.btn_anim_toggle)
        top_strip.addWidget(self.btn_prev)
        top_strip.addWidget(self.btn_next)
        st_lay.addLayout(top_strip)

        # Dedicated Mullah Nasreddin & Donkey Animation Theater
        self.anim = NasreddinAnimationWidget()
        self.anim.clicked.connect(self._play_full_anecdote)
        st_lay.addWidget(self.anim)

        # 4 Guided Sub-Tabs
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

        self.sub_stack = QStackedWidget()
        self.sub_stack.addWidget(self._build_anecdote_page())
        self.sub_stack.addWidget(self._build_grammar_lesson_page())
        self.sub_stack.addWidget(self._build_grammar_practice_page())
        self.sub_stack.addWidget(self._build_check_page())
        st_lay.addWidget(self.sub_stack, 1)

        root.addWidget(stage, 1)
        self._switch_subtab(0)

    # ---------- Page 0: Anecdote Listen & Read ----------
    def _build_anecdote_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        self._read_body = body
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 4, 6, 8)
        lay.setSpacing(10)

        ctrl = QFrame()
        ctrl.setProperty("class", "softBox")
        c_lay = QHBoxLayout(ctrl)
        c_lay.setContentsMargins(12, 8, 12, 8)
        c_lay.setSpacing(8)

        self.btn_play_all = QPushButton()
        self.btn_play_all.setProperty("class", "primaryBtn")
        self.btn_play_all.clicked.connect(self._play_full_anecdote)

        self.btn_stop = QPushButton()
        self.btn_stop.setProperty("class", "secondaryBtn")
        self.btn_stop.clicked.connect(self._stop_sequence)

        self.chk_latin = QCheckBox()
        self.chk_latin.setChecked(True)
        self.chk_latin.toggled.connect(self._rebuild_sentences_ui)

        self.chk_de = QCheckBox()
        self.chk_de.setChecked(True)
        self.chk_de.toggled.connect(self._rebuild_sentences_ui)

        self.btn_rec = QPushButton()
        self.btn_rec.setProperty("class", "blueBtn")
        self.btn_rec.clicked.connect(self._toggle_record)

        self.btn_play_rec = QPushButton()
        self.btn_play_rec.setProperty("class", "secondaryBtn")
        self.btn_play_rec.setEnabled(False)
        self.btn_play_rec.clicked.connect(self.audio.play_last_recording)
        self.audio.recording_finished.connect(lambda _p: self.btn_play_rec.setEnabled(True))

        c_lay.addWidget(self.btn_play_all)
        c_lay.addWidget(self.btn_stop)
        c_lay.addWidget(self.chk_latin)
        c_lay.addWidget(self.chk_de)
        c_lay.addStretch(1)
        c_lay.addWidget(self.btn_rec)
        c_lay.addWidget(self.btn_play_rec)
        lay.addWidget(ctrl)

        self.sentences_box = QVBoxLayout()
        self.sentences_box.setSpacing(10)
        lay.addLayout(self.sentences_box)

        # Moral / Pointe card
        moral_card = QFrame()
        moral_card.setProperty("class", "proverbBox")
        m_lay = QHBoxLayout(moral_card)
        m_lay.setContentsMargins(14, 10, 14, 10)
        m_lay.setSpacing(12)
        m_txt = QVBoxLayout()
        m_txt.setSpacing(3)
        self.lbl_moral_badge = QLabel()
        self.lbl_moral_badge.setProperty("class", "badgeCedar")
        self.lbl_moral_ar = QLabel()
        self.lbl_moral_ar.setProperty("class", "arabicSentence")
        self.lbl_moral_ar.setWordWrap(True)
        self.lbl_moral_ar.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_moral_de = QLabel()
        self.lbl_moral_de.setProperty("class", "muted")
        self.lbl_moral_de.setWordWrap(True)
        m_txt.addWidget(self.lbl_moral_badge, 0, Qt.AlignmentFlag.AlignLeft)
        m_txt.addWidget(self.lbl_moral_ar)
        m_txt.addWidget(self.lbl_moral_de)
        self.btn_play_moral = QPushButton()
        self.btn_play_moral.setProperty("class", "primaryBtn")
        self.btn_play_moral.clicked.connect(self._play_moral)
        m_lay.addLayout(m_txt, 1)
        m_lay.addWidget(self.btn_play_moral, 0, Qt.AlignmentFlag.AlignVCenter)
        lay.addWidget(moral_card)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_gram = QPushButton()
        self.btn_go_gram.setProperty("class", "tealBtn")
        self.btn_go_gram.clicked.connect(lambda: self._switch_subtab(1))
        foot.addWidget(self.btn_go_gram)
        lay.addLayout(foot)
        lay.addStretch(1)

        scroll.setWidget(body)
        return scroll

    # ---------- Page 1: Slow Grammar Explanation & Clickable Audio Examples ----------
    def _build_grammar_lesson_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        self._gram_lesson_body = body
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 4, 6, 8)
        lay.setSpacing(10)

        exp_card = QFrame()
        exp_card.setProperty("class", "card")
        e_lay = QVBoxLayout(exp_card)
        e_lay.setContentsMargins(16, 14, 16, 14)
        e_lay.setSpacing(8)
        self.lbl_g_topic = QLabel()
        self.lbl_g_topic.setProperty("class", "h2")
        self.lbl_g_topic.setWordWrap(True)
        self.lbl_g_exp = QLabel()
        self.lbl_g_exp.setWordWrap(True)
        e_lay.addWidget(self.lbl_g_topic)
        e_lay.addWidget(self.lbl_g_exp)

        rule_box = QFrame()
        rule_box.setProperty("class", "proverbBox")
        r_lay = QVBoxLayout(rule_box)
        r_lay.setContentsMargins(12, 8, 12, 8)
        self.lbl_g_rule = QLabel()
        self.lbl_g_rule.setProperty("class", "h3")
        self.lbl_g_rule.setWordWrap(True)
        r_lay.addWidget(self.lbl_g_rule)
        e_lay.addWidget(rule_box)
        lay.addWidget(exp_card)

        # Interactive Grammar Mindmap for Stufe B Lesson
        mm_head = QLabel("🧠 Grammatik-Mindmap (Klicken zum Anhören)")
        mm_head.setProperty("class", "h2")
        self.lbl_b_mm_head = mm_head
        lay.addWidget(mm_head)

        self.b_mindmap = GrammarMindmapWidget()
        self.b_mindmap.setMinimumHeight(340)
        self.b_mindmap.setMaximumHeight(380)
        self.b_mindmap.node_selected.connect(self._on_b_mindmap_clicked)
        lay.addWidget(self.b_mindmap)

        self.lbl_g_ex_head = QLabel()
        self.lbl_g_ex_head.setProperty("class", "h2")
        lay.addWidget(self.lbl_g_ex_head)

        self.g_examples_box = QVBoxLayout()
        self.g_examples_box.setSpacing(8)
        lay.addLayout(self.g_examples_box)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_practice = QPushButton()
        self.btn_go_practice.setProperty("class", "tealBtn")
        self.btn_go_practice.clicked.connect(lambda: self._switch_subtab(2))
        foot.addWidget(self.btn_go_practice)
        lay.addLayout(foot)
        lay.addStretch(1)

        scroll.setWidget(body)
        return scroll

    # ---------- Page 2: Interactive Grammar Exercises (3 per Anecdote) ----------
    def _build_grammar_practice_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        self._gram_prac_body = body
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 4, 6, 8)
        lay.setSpacing(10)

        head_row = QHBoxLayout()
        self.lbl_gp_title = QLabel()
        self.lbl_gp_title.setProperty("class", "h2")
        self.lbl_gp_score = QLabel("0 / 3 ✓")
        self.lbl_gp_score.setProperty("class", "badgeTeal")
        head_row.addWidget(self.lbl_gp_title, 1)
        head_row.addWidget(self.lbl_gp_score)
        lay.addLayout(head_row)

        self.g_exercises_box = QVBoxLayout()
        self.g_exercises_box.setSpacing(10)
        lay.addLayout(self.g_exercises_box)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self.btn_go_check = QPushButton()
        self.btn_go_check.setProperty("class", "tealBtn")
        self.btn_go_check.clicked.connect(lambda: self._switch_subtab(3))
        foot.addWidget(self.btn_go_check)
        lay.addLayout(foot)
        lay.addStretch(1)

        scroll.setWidget(body)
        return scroll

    # ---------- Page 3: Cloze & 100% Comprehension Check ----------
    def _build_check_page(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        self._check_body = body
        lay = QVBoxLayout(body)
        lay.setContentsMargins(2, 4, 6, 8)
        lay.setSpacing(10)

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
        self.bar_comp = QProgressBar()
        self.bar_comp.setRange(0, 100)
        self.bar_comp.setTextVisible(False)
        m_lay.addWidget(self.bar_comp)
        lay.addWidget(meter)

        self.banner_100 = QFrame()
        self.banner_100.setObjectName("BannerB100")
        self.banner_100.setStyleSheet(
            "QFrame#BannerB100 { background-color: #E8F4F2; border: 2px solid #0F766E; border-radius: 14px; }"
        )
        b_lay = QHBoxLayout(self.banner_100)
        b_lay.setContentsMargins(14, 10, 14, 10)
        self.lbl_banner_100 = QLabel()
        self.lbl_banner_100.setProperty("class", "h2")
        self.lbl_banner_100.setStyleSheet("color: #0F766E;")
        self.btn_next_100 = QPushButton()
        self.btn_next_100.setProperty("class", "tealBtn")
        self.btn_next_100.clicked.connect(lambda: self._step(1))
        b_lay.addWidget(self.lbl_banner_100, 1)
        b_lay.addWidget(self.btn_next_100)
        self.banner_100.setVisible(False)
        lay.addWidget(self.banner_100)

        self.lbl_cloze_head = QLabel()
        self.lbl_cloze_head.setProperty("class", "h2")
        lay.addWidget(self.lbl_cloze_head)
        self.cloze_box = QVBoxLayout()
        self.cloze_box.setSpacing(8)
        lay.addLayout(self.cloze_box)

        self.lbl_comp_head = QLabel()
        self.lbl_comp_head.setProperty("class", "h2")
        lay.addWidget(self.lbl_comp_head)
        self.comp_box = QVBoxLayout()
        self.comp_box.setSpacing(8)
        lay.addLayout(self.comp_box)

        lay.addStretch(1)
        scroll.setWidget(body)
        return scroll

    # ------------------------------------------------------------------ Language & Filtering
    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.anim.set_language(lang)

        self.lbl_sb_title.setText(tr(lang, "lbSidebarTitle"))
        self.inp_search.setPlaceholderText(tr(lang, "lbSearchPlaceholder"))
        self.btn_f_all.setText(tr(lang, "l2FilterAll"))
        self.btn_f_open.setText(tr(lang, "l2FilterOpen"))
        self.btn_f_done.setText(tr(lang, "l2FilterDone"))
        self._update_filter_styles()

        self.btn_prev.setText(tr(lang, "prev"))
        self.btn_next.setText(tr(lang, "next"))
        self.btn_anim_toggle.setText(tr(lang, "l2AnimPause") if self.anim.is_playing() else tr(lang, "l2AnimPlay"))

        for btn, key in zip(self.sub_buttons, ["lbSubStory", "lbSubGrammar", "lbSubPractice", "lbSubCheck"]):
            btn.setText(tr(lang, key))

        self.btn_play_all.setText(tr(lang, "lbPlayAnecdote"))
        self.btn_stop.setText(tr(lang, "l2Stop"))
        self.chk_latin.setText(tr(lang, "l2ShowLatin"))
        self.chk_de.setText(tr(lang, "l2ShowGerman"))
        self.btn_rec.setText(tr(lang, "stopRecord") if self.audio.is_recording else tr(lang, "recordVoice"))
        self.btn_play_rec.setText(tr(lang, "playRec"))
        self.lbl_moral_badge.setText(tr(lang, "lbMoralBadge"))
        self.btn_play_moral.setText(tr(lang, "lbPlayMoral"))
        self.btn_go_gram.setText(tr(lang, "lbGoGrammar"))

        self.lbl_g_ex_head.setText(tr(lang, "lbExamplesHead"))
        self.btn_go_practice.setText(tr(lang, "lbGoPractice"))
        self.lbl_gp_title.setText(tr(lang, "lbPracticeTitle"))
        self.btn_go_check.setText(tr(lang, "lbGoCheck"))

        self.lbl_meter_title.setText(tr(lang, "lbMeterTitle"))
        self.lbl_banner_100.setText(tr(lang, "lbBanner100"))
        self.btn_next_100.setText(tr(lang, "lbNextAnecdote"))
        self.lbl_cloze_head.setText(tr(lang, "l2ClozeHead"))
        self.lbl_comp_head.setText(tr(lang, "lbCompHead"))

        self._populate_unit_filter()
        self._refresh_list()
        if self._current:
            self._render_current()

    def refresh(self) -> None:
        self._data = self.store.get_levelb_nasreddin()
        self._units = self._data.get("units", [])
        self._anecdotes = self._data.get("anecdotes", [])
        self._populate_unit_filter()
        self._apply_filters()
        if self._current:
            self._render_current()

    def _populate_unit_filter(self) -> None:
        cur = self.cmb_unit.currentData()
        self.cmb_unit.blockSignals(True)
        self.cmb_unit.clear()
        self.cmb_unit.addItem(tr(self.lang, "lbAllUnits"), "")
        for u in self._units:
            self.cmb_unit.addItem(u["name_ar"] if self.lang == "ar" else u["name_de"], u["id"])
        if cur:
            idx = self.cmb_unit.findData(cur)
            if idx >= 0:
                self.cmb_unit.setCurrentIndex(idx)
        self.cmb_unit.blockSignals(False)

    def _set_status_filter(self, st: str) -> None:
        self.status_filter = st
        self._update_filter_styles()
        self._apply_filters()

    def _update_filter_styles(self) -> None:
        for key, btn in (("all", self.btn_f_all), ("open", self.btn_f_open), ("done", self.btn_f_done)):
            btn.setProperty("active", "true" if self.status_filter == key else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _done_set(self) -> set[str]:
        return set(self.store.get_progress().get("completed_nasreddin", []))

    def _apply_filters(self) -> None:
        uid = self.cmb_unit.currentData() or ""
        q = self.inp_search.text().strip().lower()
        done = self._done_set()
        out = []
        for a in self._anecdotes:
            if uid and a["unit_id"] != uid:
                continue
            is_d = a["id"] in done
            if self.status_filter == "open" and is_d:
                continue
            if self.status_filter == "done" and not is_d:
                continue
            if q:
                hay = f"{a['number']} {a['title_ar']} {a['title_de']} {a['unit_de']}".lower()
                if q not in hay:
                    continue
            out.append(a)
        self._filtered = out
        self._refresh_list()

    def _refresh_list(self) -> None:
        done = self._done_set()
        total = len(self._anecdotes)
        self.lbl_sb_prog.setText(f"{len(done)} / {total} ✓")
        self.bar_total.setMaximum(max(1, total))
        self.bar_total.setValue(len(done))

        cur_id = self._current["id"] if self._current else ""
        self.list_anecdotes.blockSignals(True)
        self.list_anecdotes.clear()
        sel_row = -1
        for row, a in enumerate(self._filtered):
            mark = " ✓" if a["id"] in done else ""
            txt = f"{a['number']:02d}. {a['title_ar']}{mark}" if self.lang == "ar" else f"{a['number']:02d}. {a['title_de']} · {a['title_ar']}{mark}"
            item = QListWidgetItem(txt)
            item.setData(Qt.ItemDataRole.UserRole, a["id"])
            self.list_anecdotes.addItem(item)
            if a["id"] == cur_id:
                sel_row = row
        if sel_row >= 0:
            self.list_anecdotes.setCurrentRow(sel_row)
        self.list_anecdotes.blockSignals(False)

    def _on_list_row_changed(self, row: int) -> None:
        if 0 <= row < len(self._filtered):
            self.select_anecdote(self._filtered[row]["id"])

    def _step(self, delta: int) -> None:
        if not self._filtered or not self._current:
            return
        ids = [a["id"] for a in self._filtered]
        cur = ids.index(self._current["id"]) if self._current["id"] in ids else 0
        self.select_anecdote(ids[(cur + delta) % len(ids)])
        self._switch_subtab(0)

    def _switch_subtab(self, idx: int) -> None:
        self._stop_sequence()
        self._active_subtab = idx
        self.sub_stack.setCurrentIndex(idx)
        for i, btn in enumerate(self.sub_buttons):
            btn.setProperty("active", "true" if i == idx else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _toggle_anim(self) -> None:
        playing = self.anim.toggle_play()
        self.btn_anim_toggle.setText(tr(self.lang, "l2AnimPause") if playing else tr(self.lang, "l2AnimPlay"))

    # ------------------------------------------------------------------ Rendering
    def select_anecdote(self, anecdote_id: str) -> None:
        self._stop_sequence()
        found = next((a for a in self._anecdotes if a["id"] == anecdote_id), None)
        if not found:
            return
        self._current = found
        self._gram_solved = {}
        self._cloze_solved = {}
        self._comp_solved = {}
        self._render_current()
        self._refresh_list()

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

    def _render_current(self) -> None:
        a = self._current
        if not a:
            return
        done = a["id"] in self._done_set()
        unit_label = a["unit_ar"] if self.lang == "ar" else a["unit_de"]
        self.lbl_meta.setText(f"#{a['number']:02d} · {unit_label} · {a['level']}")
        self.lbl_status.setText(tr(self.lang, "l2StatusDone") if done else tr(self.lang, "l2StatusOpen"))
        self.lbl_status.setProperty("class", "badgeTeal" if done else "badgeNeutral")
        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)

        sents = a.get("sentences", [])
        s0 = sents[0] if sents else {"ar": a["title_ar"], "de": a["title_de"], "grammar_tag": ""}
        self.anim.set_anecdote(
            scene_id=a.get("scene", "donkey"),
            title_ar=a["title_ar"],
            title_de=a["title_de"],
            badge_text=f"#{a['number']:02d} · {a['level']}",
            first_ar=s0["ar"],
            first_de=s0["de"],
            grammar_tag=s0.get("grammar_tag", ""),
        )

        moral = a.get("moral") or {}
        self.lbl_moral_ar.setText(moral.get("ar", ""))
        self.lbl_moral_de.setText(
            moral.get("latin", "") if self.lang == "ar" else f"{moral.get('de', '')}  ·  ({moral.get('latin', '')})"
        )

        self._rebuild_sentences_ui()
        self._rebuild_grammar_lesson_ui()
        self._rebuild_grammar_practice_ui()
        self._rebuild_check_ui()

    def _rebuild_sentences_ui(self) -> None:
        a = self._current
        if not a:
            return
        self._clear_layout(self.sentences_box)
        self._sentence_labels = []
        show_lat = self.chk_latin.isChecked()
        show_de = self.chk_de.isChecked()

        sents = a.get("sentences", [])
        for idx, sent in enumerate(sents):
            is_active = idx == self._active_sentence_idx
            card = QFrame()
            card.setProperty("class", "hintBox" if is_active else "card")
            min_h = 84 + (20 if show_lat else 0) + (24 if (show_de and self.lang != "ar") else 0)
            card.setMinimumHeight(min_h)
            card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
            c_lay = QHBoxLayout(card)
            c_lay.setContentsMargins(14, 10, 14, 10)
            c_lay.setSpacing(12)

            btn_play = QPushButton(f"🔊 {idx + 1}")
            btn_play.setProperty("class", "primaryBtn" if is_active else "secondaryBtn")
            btn_play.setFixedWidth(68)
            btn_play.clicked.connect(lambda _=False, i=idx: self._play_sentence(i))
            c_lay.addWidget(btn_play, 0, Qt.AlignmentFlag.AlignVCenter)

            col = QVBoxLayout()
            col.setSpacing(3)
            if sent.get("grammar_tag"):
                tag = QLabel(f"📘 {sent['grammar_tag']}")
                tag.setProperty("class", "badgeTeal")
                col.addWidget(tag, 0, Qt.AlignmentFlag.AlignLeft)

            lbl_ar = QLabel(sent["ar"])
            lbl_ar.setProperty("class", "arabicSentence")
            lbl_ar.setWordWrap(True)
            lbl_ar.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            col.addWidget(lbl_ar)
            self._sentence_labels.append(lbl_ar)

            if show_lat:
                lbl_l = QLabel(sent["latin"])
                lbl_l.setProperty("class", "muted")
                lbl_l.setWordWrap(True)
                col.addWidget(lbl_l)

            if show_de and self.lang != "ar":
                lbl_d = QLabel(sent["de"])
                lbl_d.setProperty("class", "h3")
                lbl_d.setWordWrap(True)
                col.addWidget(lbl_d)

            c_lay.addLayout(col, 1)
            self.sentences_box.addWidget(card)

        card_h = 98 + (20 if show_lat else 0) + (24 if (show_de and self.lang != "ar") else 0)
        self._read_body.setMinimumHeight(250 + len(sents) * (card_h + 12))
        self._read_body.updateGeometry()

    def _play_sentence(self, idx: int) -> None:
        a = self._current
        if not a:
            return
        sents = a.get("sentences", [])
        if not (0 <= idx < len(sents)):
            return
        self._stop_sequence()
        self._active_sentence_idx = idx
        self._rebuild_sentences_ui()
        sent = sents[idx]
        self.anim.set_line(sent["ar"], sent["de"], sent.get("grammar_tag", ""), speaking_ticks=130)
        self.audio.play_arabic(sent["ar"])
        self._marker.follow(self._sentence_labels[idx], sent["ar"])

    def _play_moral(self) -> None:
        a = self._current
        if not a:
            return
        m = a.get("moral") or {}
        if m.get("ar"):
            self.anim.set_line(m["ar"], m.get("de", ""), is_moral=True, speaking_ticks=130)
            self.audio.play_arabic(m["ar"])

    def _play_full_anecdote(self) -> None:
        a = self._current
        if not a:
            return
        self._stop_sequence()
        self._play_queue = [(s["ar"], i) for i, s in enumerate(a.get("sentences", []))]
        self._play_next_in_queue()
        if self._play_queue:
            self._seq_timer.start()

    def _play_next_in_queue(self) -> None:
        if not self._play_queue:
            self._stop_sequence()
            return
        text_ar, idx = self._play_queue.pop(0)
        self._active_sentence_idx = idx
        self._rebuild_sentences_ui()
        if self._current and 0 <= idx < len(self._current.get("sentences", [])):
            s = self._current["sentences"][idx]
            self.anim.set_line(s["ar"], s["de"], s.get("grammar_tag", ""), speaking_ticks=130)
        self.audio.play_arabic(text_ar)
        if 0 <= idx < len(self._sentence_labels):
            self._marker.follow(self._sentence_labels[idx], text_ar)
        if not self._play_queue:
            self._seq_timer.stop()

    def _stop_sequence(self) -> None:
        self._seq_timer.stop()
        self._marker.stop()
        self._play_queue.clear()
        if self._active_sentence_idx != -1:
            self._active_sentence_idx = -1
            if self._current:
                self._rebuild_sentences_ui()

    def _toggle_record(self) -> None:
        rec = self.audio.toggle_recording()
        self.btn_rec.setProperty("recording", "true" if rec else "false")
        self.btn_rec.setText(tr(self.lang, "stopRecord") if rec else tr(self.lang, "recordVoice"))
        self.btn_rec.style().unpolish(self.btn_rec)
        self.btn_rec.style().polish(self.btn_rec)

    # ---------- Page 1: Grammar Lesson ----------
    def _rebuild_grammar_lesson_ui(self) -> None:
        a = self._current
        if not a:
            return
        g = a.get("grammar") or {}
        self.lbl_g_topic.setText(g.get("topic_ar", "") if self.lang == "ar" else g.get("topic_de", ""))
        self.lbl_g_exp.setText(g.get("explanation_ar", "") if self.lang == "ar" else g.get("explanation_de", ""))
        self.lbl_g_rule.setText(g.get("rule_ar", "") if self.lang == "ar" else g.get("rule_de", ""))

        self._clear_layout(self.g_examples_box)
        examples = g.get("examples", [])
        for ex in examples:
            card = QFrame()
            card.setProperty("class", "card")
            card.setMinimumHeight(86)
            lay = QHBoxLayout(card)
            lay.setContentsMargins(14, 10, 14, 10)
            lay.setSpacing(12)

            btn = QPushButton("🔊")
            btn.setProperty("class", "secondaryBtn")
            btn.setFixedWidth(48)
            btn.clicked.connect(
                lambda _=False, ar=ex["ar"], de=ex["de"], note=ex.get("note_de", ""): self._play_grammar_ex(ar, de, note)
            )
            lay.addWidget(btn)

            col = QVBoxLayout()
            col.setSpacing(2)
            lbl_ar = QLabel(ex["ar"])
            lbl_ar.setProperty("class", "arabicSentence")
            lbl_ar.setWordWrap(True)
            lbl_ar.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            col.addWidget(lbl_ar)

            if self.lang != "ar":
                lbl_d = QLabel(f"{ex['de']}  ({ex['latin']})  ·  {ex.get('note_de', '')}")
                lbl_d.setProperty("class", "muted")
                lbl_d.setWordWrap(True)
                col.addWidget(lbl_d)
            lay.addLayout(col, 1)
            self.g_examples_box.addWidget(card)

        # Build interactive 3-branch Grammar Mindmap for this Nasreddin grammar unit
        ex_nodes_r = [
            {
                "ar": ex["ar"],
                "de": ex["de"][:32] + ("…" if len(ex["de"]) > 32 else ""),
                "detail_de": f"{ex['de']} · {ex.get('note_de', '')}",
                "detail_ar": ex["ar"],
            }
            for ex in examples[:2]
        ]
        ex_nodes_l = [
            {
                "ar": ex["ar"],
                "de": ex["de"][:32] + ("…" if len(ex["de"]) > 32 else ""),
                "detail_de": f"{ex['de']} · {ex.get('note_de', '')}",
                "detail_ar": ex["ar"],
            }
            for ex in examples[2:4]
        ]
        self.b_mindmap.set_language(self.lang)
        self.b_mindmap.set_chapter_mindmap(
            {
                "center_ar": g.get("topic_ar", ""),
                "center_de": g.get("topic_de", ""),
                "accent": "#0F766E",
                "branches": [
                    {
                        "id": "rule",
                        "side": "left",
                        "color": "#B45309",
                        "title_de": "Merkregel",
                        "title_ar": "القَاعِدَةُ",
                        "nodes": [
                            {
                                "ar": g.get("topic_ar", ""),
                                "de": (g.get("rule_de", "")[:34] + "…") if len(g.get("rule_de", "")) > 34 else g.get("rule_de", ""),
                                "detail_de": g.get("rule_de", ""),
                                "detail_ar": g.get("rule_ar", ""),
                            }
                        ],
                    },
                    {
                        "id": "ex_l",
                        "side": "left",
                        "color": "#4F46E5",
                        "title_de": "Beispiele 3–4",
                        "title_ar": "أَمْثِلَةٌ ٣–٤",
                        "nodes": ex_nodes_l or ex_nodes_r[:1],
                    },
                    {
                        "id": "ex_r",
                        "side": "right",
                        "color": "#0F766E",
                        "title_de": "Beispiele 1–2",
                        "title_ar": "أَمْثِلَةٌ ١–٢",
                        "nodes": ex_nodes_r,
                    },
                ],
            }
        )
        self.b_mindmap.setMinimumHeight(340)
        self.lbl_b_mm_head.setText(
            "🧠 الخَرِيطَةُ الذِّهْنِيَّةُ لِلْقَاعِدَةِ (اُنْقُرْ لِلِاسْتِمَاعِ)"
            if self.lang == "ar"
            else "🧠 Grammatik-Mindmap zu dieser Lektion (Klicken zum Anhören)"
        )

        self._gram_lesson_body.setMinimumHeight(720 + len(examples) * 100)
        self._gram_lesson_body.updateGeometry()

    def set_dark_mode(self, dark: bool) -> None:
        self.b_mindmap.set_dark_mode(dark)

    def _on_b_mindmap_clicked(self, node: dict[str, Any]) -> None:
        ar = (node.get("ar") or "").strip()
        if ar:
            self._play_grammar_ex(ar, node.get("de", ""), node.get("detail_de", ""))

    def _play_grammar_ex(self, ar: str, de: str, note: str) -> None:
        self.anim.set_line(ar, de, note, speaking_ticks=100)
        self.audio.play_arabic(ar)

    # ---------- Page 2: Grammar Practice (3 Interactive Exercises) ----------
    def _rebuild_grammar_practice_ui(self) -> None:
        a = self._current
        if not a:
            return
        self._clear_layout(self.g_exercises_box)
        self._gram_widgets.clear()

        exercises = a.get("grammar_exercises", [])
        for idx, ex in enumerate(exercises):
            card = QFrame()
            card.setProperty("class", "card")
            card.setMinimumHeight(148)
            lay = QVBoxLayout(card)
            lay.setContentsMargins(14, 12, 14, 12)
            lay.setSpacing(8)

            prompt = ex["prompt_ar"] if self.lang == "ar" else f"{idx + 1}. {ex['prompt_de']}"
            lbl_p = QLabel(prompt)
            lbl_p.setProperty("class", "h3")
            lbl_p.setWordWrap(True)
            lay.addWidget(lbl_p)

            lbl_s = QLabel(ex["sentence_ar"])
            lbl_s.setProperty("class", "arabicSentence")
            lbl_s.setWordWrap(True)
            lbl_s.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            lay.addWidget(lbl_s)

            row = QHBoxLayout()
            row.setSpacing(8)
            btns: list[QPushButton] = []
            solved = self._gram_solved.get(idx, False)
            for oi, opt in enumerate(ex["options"]):
                ob = QPushButton(opt)
                ob.setProperty("class", "quizOption")
                ob.setFont(QFont("Amiri", 16))
                if solved and oi == ex["correct_index"]:
                    ob.setProperty("state", "correct")
                ob.clicked.connect(lambda _=False, gi=idx, oidx=oi, b=ob: self._answer_grammar(gi, oidx, b))
                row.addWidget(ob, 1)
                btns.append(ob)
            lay.addLayout(row)

            lbl_fb = QLabel(
                (ex["explanation_ar"] if self.lang == "ar" else f"✓ {ex['explanation_de']}") if solved else ""
            )
            lbl_fb.setWordWrap(True)
            lbl_fb.setProperty("class", "muted")
            if solved:
                lbl_fb.setStyleSheet("color: #0F766E; font-weight: 600;")
            lay.addWidget(lbl_fb)

            self._gram_widgets.append({"ex": ex, "buttons": btns, "lbl_fb": lbl_fb})
            self.g_exercises_box.addWidget(card)

        self._update_gram_score()
        self._gram_prac_body.setMinimumHeight(140 + len(exercises) * 175)
        self._gram_prac_body.updateGeometry()

    def _answer_grammar(self, g_idx: int, opt_idx: int, btn: QPushButton) -> None:
        item = self._gram_widgets[g_idx]
        ex = item["ex"]
        ok = opt_idx == ex["correct_index"]
        for b in item["buttons"]:
            b.setProperty("state", "")
            b.style().unpolish(b)
            b.style().polish(b)
        btn.setProperty("state", "correct" if ok else "wrong")
        btn.style().unpolish(btn)
        btn.style().polish(btn)

        if ok:
            self._gram_solved[g_idx] = True
            item["lbl_fb"].setStyleSheet("color: #0F766E; font-weight: 600;")
            item["lbl_fb"].setText(
                f"✓ {ex['explanation_ar']}" if self.lang == "ar" else f"✓ Richtig! {ex['explanation_de']}"
            )
            self.audio.play_arabic(ex["options"][opt_idx])
            self._update_gram_score()
            self._update_check_meter()
        else:
            item["lbl_fb"].setStyleSheet("color: #B91C1C; font-weight: 600;")
            item["lbl_fb"].setText(
                "✗ حاول مرّة أخرى وراجع القاعدة في التبويب ب."
                if self.lang == "ar"
                else "✗ Fast! Schau kurz in Tab B (Grammatik-Regel) und versuche es noch einmal."
            )

    def _update_gram_score(self) -> None:
        total = len(self._current.get("grammar_exercises", [])) if self._current else 3
        done = sum(1 for v in self._gram_solved.values() if v)
        self.lbl_gp_score.setText(f"{done} / {total} ✓")

    # ---------- Page 3: Cloze & 100% Check ----------
    def _rebuild_check_ui(self) -> None:
        a = self._current
        if not a:
            return
        self._clear_layout(self.cloze_box)
        self._clear_layout(self.comp_box)
        self._cloze_widgets.clear()
        self._comp_widgets.clear()

        for idx, cl in enumerate(a.get("cloze_exercises", [])):
            card = QFrame()
            card.setProperty("class", "card")
            card.setMinimumHeight(140)
            lay = QVBoxLayout(card)
            lay.setContentsMargins(14, 12, 14, 12)
            lay.setSpacing(8)

            solved = self._cloze_solved.get(idx, False)
            disp = cl["sentence_ar_blank"].replace("______", cl["answer"]) if solved else cl["sentence_ar_blank"]
            lbl_s = QLabel(disp)
            lbl_s.setProperty("class", "arabicSentence")
            lbl_s.setWordWrap(True)
            lbl_s.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            lay.addWidget(lbl_s)

            if self.lang != "ar":
                lbl_d = QLabel(cl["sentence_de"])
                lbl_d.setProperty("class", "muted")
                lbl_d.setWordWrap(True)
                lay.addWidget(lbl_d)

            row = QHBoxLayout()
            row.setSpacing(8)
            btns: list[QPushButton] = []
            for opt in cl["options"]:
                ob = QPushButton(opt)
                ob.setProperty("class", "quizOption")
                ob.setFont(QFont("Amiri", 16))
                if solved and opt == cl["answer"]:
                    ob.setProperty("state", "correct")
                ob.clicked.connect(lambda _=False, ci=idx, ch=opt, b=ob: self._answer_cloze(ci, ch, b))
                row.addWidget(ob, 1)
                btns.append(ob)
            lay.addLayout(row)

            lbl_fb = QLabel("✓" if solved else "")
            lbl_fb.setProperty("class", "h3")
            if solved:
                lbl_fb.setStyleSheet("color: #0F766E;")
            lay.addWidget(lbl_fb)

            self._cloze_widgets.append({"cl": cl, "lbl_s": lbl_s, "buttons": btns, "lbl_fb": lbl_fb})
            self.cloze_box.addWidget(card)

        for idx, q in enumerate(a.get("comprehension", [])):
            card = QFrame()
            card.setProperty("class", "card")
            card.setMinimumHeight(118)
            lay = QVBoxLayout(card)
            lay.setContentsMargins(14, 12, 14, 12)
            lay.setSpacing(8)

            qt = q["question_ar"] if self.lang == "ar" else f"{idx + 1}. {q['question_de']}  ({q['question_ar']})"
            lbl_q = QLabel(qt)
            lbl_q.setProperty("class", "h3")
            lbl_q.setWordWrap(True)
            lay.addWidget(lbl_q)

            opts = q["options_ar"] if self.lang == "ar" else q["options_de"]
            solved = self._comp_solved.get(idx, False)
            row = QHBoxLayout()
            row.setSpacing(8)
            btns = []
            for oi, ot in enumerate(opts):
                txt = ot if self.lang == "ar" else f"{ot} ({q['options_ar'][oi]})"
                ob = QPushButton(txt)
                ob.setProperty("class", "quizOption")
                if solved and oi == q["correct_index"]:
                    ob.setProperty("state", "correct")
                ob.clicked.connect(lambda _=False, qi=idx, oidx=oi, b=ob: self._answer_comp(qi, oidx, b))
                row.addWidget(ob, 1)
                btns.append(ob)
            lay.addLayout(row)

            lbl_fb = QLabel("✓" if solved else "")
            lbl_fb.setProperty("class", "h3")
            if solved:
                lbl_fb.setStyleSheet("color: #0F766E;")
            lay.addWidget(lbl_fb)

            self._comp_widgets.append({"q": q, "buttons": btns, "lbl_fb": lbl_fb})
            self.comp_box.addWidget(card)

        self._check_body.setMinimumHeight(760)
        self._check_body.updateGeometry()
        self._update_check_meter()

    def _answer_cloze(self, ci: int, chosen: str, btn: QPushButton) -> None:
        item = self._cloze_widgets[ci]
        cl = item["cl"]
        ok = _norm_ar(chosen) == _norm_ar(cl["answer"])
        for b in item["buttons"]:
            b.setProperty("state", "")
            b.style().unpolish(b)
            b.style().polish(b)
        btn.setProperty("state", "correct" if ok else "wrong")
        btn.style().unpolish(btn)
        btn.style().polish(btn)
        if ok:
            self._cloze_solved[ci] = True
            full = cl["sentence_ar_blank"].replace("______", cl["answer"])
            item["lbl_s"].setText(full)
            item["lbl_fb"].setStyleSheet("color: #0F766E;")
            item["lbl_fb"].setText(f"✓ {cl['answer']}")
            self.audio.play_arabic(full)
            self._update_check_meter()
        else:
            item["lbl_fb"].setStyleSheet("color: #B91C1C;")
            item["lbl_fb"].setText("✗ Probiere eine andere Lücke." if self.lang != "ar" else "✗ جرّب خيارًا آخر.")

    def _answer_comp(self, qi: int, oi: int, btn: QPushButton) -> None:
        item = self._comp_widgets[qi]
        q = item["q"]
        ok = oi == q["correct_index"]
        for b in item["buttons"]:
            b.setProperty("state", "")
            b.style().unpolish(b)
            b.style().polish(b)
        btn.setProperty("state", "correct" if ok else "wrong")
        btn.style().unpolish(btn)
        btn.style().polish(btn)
        if ok:
            self._comp_solved[qi] = True
            item["lbl_fb"].setStyleSheet("color: #0F766E;")
            item["lbl_fb"].setText("✓ Richtig verstanden!" if self.lang != "ar" else "✓ إجابة صحيحة!")
            self.audio.play_arabic(q["options_ar"][oi])
            self._update_check_meter()
        else:
            item["lbl_fb"].setStyleSheet("color: #B91C1C;")
            item["lbl_fb"].setText("✗ Schau kurz in die Anekdote." if self.lang != "ar" else "✗ راجع النادرة وجرّب مرّة أخرى.")

    def _update_check_meter(self) -> None:
        a = self._current
        if not a:
            return
        total = len(a.get("cloze_exercises", [])) + len(a.get("comprehension", []))
        solved = sum(1 for v in self._cloze_solved.values() if v) + sum(1 for v in self._comp_solved.values() if v)
        already = a["id"] in self._done_set()
        pct = 100 if (already and solved == 0) else (int(round(100 * solved / total)) if total else 0)
        self.bar_comp.setValue(pct)
        self.lbl_meter_pct.setText(f"{pct} %")

        complete = (total > 0 and solved >= total) or already
        self.banner_100.setVisible(complete)
        if total > 0 and solved >= total and not already:
            self._mark_completed(a["id"])

    def _mark_completed(self, anecdote_id: str) -> None:
        prog = self.store.get_progress()
        done = set(prog.get("completed_nasreddin", []))
        done.add(anecdote_id)
        self.store.save_progress(
            ProgressUpdateRequest(
                mastered_letters=prog.get("mastered_letters", []),
                mastered_words=prog.get("mastered_words", []),
                completed_stories=prog.get("completed_stories", []),
                completed_nasreddin=sorted(done),
                quiz_correct=prog.get("quiz_correct", 0),
                quiz_total=prog.get("quiz_total", 0),
            )
        )
        self.lbl_status.setText(tr(self.lang, "l2StatusDone"))
        self.lbl_status.setProperty("class", "badgeTeal")
        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)
        self._refresh_list()
        self.progress_changed.emit()
