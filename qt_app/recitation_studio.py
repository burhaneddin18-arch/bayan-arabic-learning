"""
Recitation & Slow Computer Auto-Typing Studio (Menüfenster) for Bayan v9.0.0.

Accessible from Top Menu Bar ('Ansicht -> Rezitations- & Auto-Tipp-Studio…', Ctrl+R)
and directly from Level C Lyrics Carousel.

Features:
- Loads texts & lyrics from ALL levels:
    * Stufe C · Alfiyyat Ibn Mālik (68 chapters · 134 verses & 136 Schawāhid)
    * Stufe B · Mullah Nasreddin (30 anecdotes)
    * Stufe 2 · 100 Comic Conversations & Proverbs
    * Custom User Text (paste/enter any Arabic sentences!)
- Recites sentences/verses using Bayan's 100% local human-like neural Arabic voice
- Simultaneously auto-types each sentence slowly character-by-character directly
  underneath the text in a crisp Figma Computer-Typewriter box with blinking cursor (▌),
  adjustable speed slider (40ms–260ms/char), optional parallel Latin computer spelling,
  and a live illuminating Arabic PC keyboard strip showing each pressed key!
- Includes an interactive 'Selbst mittippen' line for typing practice with live accuracy feedback.
"""

from __future__ import annotations

import re
from typing import Any

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from app.template_store import TemplateStore
from qt_app.audio_engine import OfflineAudioEngine

ARABIC_DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")

# Standard Arabic 101 PC Keyboard rows for live visual key illumination
AR_KB_ROWS: list[list[str]] = [
    ["ض", "ص", "ث", "ق", "ف", "غ", "ع", "ه", "خ", "ح", "ج", "د"],
    ["ش", "س", "ي", "ب", "ل", "ا", "ت", "ن", "م", "ك", "ط"],
    ["ئ", "ء", "ؤ", "ر", "لا", "ى", "ة", "و", "ز", "ظ"],
]


def _base_key_char(ch: str) -> str:
    if ch in ("أ", "إ", "آ"):
        return "ا"
    return ch


def _norm_cmp(s: str) -> str:
    cleaned = ARABIC_DIACRITICS_RE.sub("", (s or "").strip())
    return re.sub(r"[\s.,!?؟،:؛—\-]+", "", cleaned).replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")


class RecitationStudioDialog(QDialog):
    """Dedicated Figma-styled Menu Window for Arabic Text & Lyric Recitation + Slow Computer Auto-Typing."""

    def __init__(
        self,
        store: TemplateStore,
        audio: OfflineAudioEngine,
        *,
        initial_source: str = "levelc",
        initial_item_id: str = "",
        lang: str = "de",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = lang

        self.setWindowTitle(
            "بَيَان · اِسْتُودْيُو الإِلْقَاءِ وَالكِتَابَةِ التِّلْقَائِيَّةِ"
            if lang == "ar"
            else "Bayan · Rezitations- & Computer-Auto-Tipp-Studio"
        )
        self.resize(1120, 770)
        self.setMinimumSize(940, 660)

        self._items_map: list[dict[str, Any]] = []
        self._sentences: list[dict[str, str]] = []
        self._sent_idx: int = 0

        # Auto-typing state
        self._ar_target: str = ""
        self._lat_target: str = ""
        self._ar_pos: int = 0
        self._lat_pos: int = 0
        self._auto_advance: bool = False
        self._with_audio: bool = True
        self._paused: bool = False
        self._cursor_on: bool = True
        self._kb_buttons: dict[str, QLabel] = {}
        self._active_kb_key: str = ""

        self._type_timer = QTimer(self)
        self._type_timer.setInterval(120)
        self._type_timer.timeout.connect(self._tick_typewriter)

        self._cursor_timer = QTimer(self)
        self._cursor_timer.setInterval(480)
        self._cursor_timer.timeout.connect(self._blink_cursor)
        self._cursor_timer.start()

        self._next_pause_timer = QTimer(self)
        self._next_pause_timer.setSingleShot(True)
        self._next_pause_timer.timeout.connect(self._advance_after_sentence)

        self._build_ui()
        self._select_initial_source(initial_source, initial_item_id)

    # ------------------------------------------------------------------ UI Build
    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(10)

        # ==================== HEADER & SOURCE PICKER ====================
        hdr = QFrame()
        hdr.setProperty("class", "card")
        hl = QHBoxLayout(hdr)
        hl.setContentsMargins(14, 10, 14, 10)
        hl.setSpacing(10)

        title = QLabel("🎙 Rezitations- & Auto-Tipp-Studio")
        title.setProperty("class", "h2")

        self.cmb_source = QComboBox()
        self.cmb_source.setMinimumWidth(295)
        self.cmb_source.addItem("📜 Stufe C · Alfiyyat Ibn Mālik (68 Kap.)", "levelc")
        self.cmb_source.addItem("🎭 Stufe B · Mullah Nasreddin (30)", "levelb")
        self.cmb_source.addItem("💬 Stufe 2 · 100 Comics & Sprüche", "level2")
        self.cmb_source.addItem("✍️ Eigener Text (Freie Eingabe)", "custom")
        self.cmb_source.currentIndexChanged.connect(self._on_source_changed)

        self.cmb_item = QComboBox()
        self.cmb_item.setMinimumWidth(300)
        self.cmb_item.currentIndexChanged.connect(self._on_item_changed)

        self.lbl_counter = QLabel("Satz 1 / 1")
        self.lbl_counter.setProperty("class", "badgeIndigo")

        hl.addWidget(title)
        hl.addWidget(self.cmb_source)
        hl.addWidget(self.cmb_item, 1)
        hl.addWidget(self.lbl_counter)
        root.addWidget(hdr)

        # Custom Text Input Box (only visible when source == 'custom')
        self.custom_frame = QFrame()
        self.custom_frame.setProperty("class", "editBox")
        cfl = QHBoxLayout(self.custom_frame)
        cfl.setContentsMargins(12, 8, 12, 8)
        cfl.setSpacing(8)
        self.inp_custom = QPlainTextEdit("السَّلَامُ عَلَيْكُمْ وَرَحْمَةُ اللّٰهِ\nالعِلْمُ نُورٌ وَالجَهْلُ ظُلْمَةٌ")
        self.inp_custom.setFont(QFont("Amiri", 14))
        self.inp_custom.setFixedHeight(64)
        btn_load_custom = QPushButton("✓ Übernehmen")
        btn_load_custom.setProperty("class", "indigoBtn")
        btn_load_custom.clicked.connect(self._load_custom_lines)
        cfl.addWidget(self.inp_custom, 1)
        cfl.addWidget(btn_load_custom)
        self.custom_frame.setVisible(False)
        root.addWidget(self.custom_frame)

        # ==================== UPPER STAGE: RECITED LYRIC / TEXT ====================
        stage = QFrame()
        stage.setProperty("class", "carouselHero")
        sl = QVBoxLayout(stage)
        sl.setContentsMargins(20, 14, 20, 14)
        sl.setSpacing(6)

        st_top = QHBoxLayout()
        self.lbl_stage_badge = QLabel("Alfiyyat Ibn Mālik · بَحْرُ الرَّجَزِ")
        self.lbl_stage_badge.setProperty("class", "badgeCedar")
        self.lbl_voice_badge = QLabel("🔊 Menschliche Neural-Stimme (ar-SA-HamedNeural)")
        self.lbl_voice_badge.setProperty("class", "badgeTeal")
        st_top.addWidget(self.lbl_stage_badge)
        st_top.addStretch(1)
        st_top.addWidget(self.lbl_voice_badge)
        sl.addLayout(st_top)

        self.lbl_target_ar = QLabel()
        self.lbl_target_ar.setFont(QFont("Amiri", 25, QFont.Weight.Bold))
        self.lbl_target_ar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_target_ar.setWordWrap(True)
        self.lbl_target_ar.setMinimumHeight(56)
        sl.addWidget(self.lbl_target_ar)

        self.lbl_target_lat = QLabel()
        self.lbl_target_lat.setProperty("class", "muted")
        self.lbl_target_lat.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_target_lat.setWordWrap(True)
        sl.addWidget(self.lbl_target_lat)

        self.lbl_target_de = QLabel()
        self.lbl_target_de.setStyleSheet("font-size: 14px; font-weight: 600;")
        self.lbl_target_de.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_target_de.setWordWrap(True)
        sl.addWidget(self.lbl_target_de)

        self.bar_seq = QProgressBar()
        self.bar_seq.setTextVisible(False)
        sl.addWidget(self.bar_seq)
        root.addWidget(stage)

        # ==================== CONTROL STRIP (2 CLEAN ROWS: TRANSPORT + TEMPO/OPTIONS) ====================
        ctrl = QFrame()
        ctrl.setProperty("class", "card")
        cv = QVBoxLayout(ctrl)
        cv.setContentsMargins(14, 10, 14, 10)
        cv.setSpacing(8)

        row_transport = QHBoxLayout()
        row_transport.setSpacing(8)

        self.btn_prev = QPushButton("← Zurück")
        self.btn_prev.setProperty("class", "secondaryBtn")
        self.btn_prev.clicked.connect(lambda: self._step_sentence(-1))

        self.btn_play_both = QPushButton("▶ Rezitieren && Auto-Tippen")
        self.btn_play_both.setProperty("class", "primaryBtn")
        self.btn_play_both.clicked.connect(lambda: self.start_playback(with_audio=True, auto_advance=True))

        self.btn_type_only = QPushButton("⌨️ Nur Auto-Tippen")
        self.btn_type_only.setProperty("class", "indigoBtn")
        self.btn_type_only.clicked.connect(lambda: self.start_playback(with_audio=False, auto_advance=True))

        self.btn_pause = QPushButton("⏸ Pause")
        self.btn_pause.setProperty("class", "secondaryBtn")
        self.btn_pause.clicked.connect(self._toggle_pause)

        self.btn_stop = QPushButton("⏹ Stopp")
        self.btn_stop.setProperty("class", "secondaryBtn")
        self.btn_stop.clicked.connect(self.stop_playback)

        self.btn_next = QPushButton("Weiter →")
        self.btn_next.setProperty("class", "secondaryBtn")
        self.btn_next.clicked.connect(lambda: self._step_sentence(1))

        row_transport.addWidget(self.btn_prev)
        row_transport.addWidget(self.btn_play_both)
        row_transport.addWidget(self.btn_type_only)
        row_transport.addWidget(self.btn_pause)
        row_transport.addWidget(self.btn_stop)
        row_transport.addWidget(self.btn_next)
        row_transport.addStretch(1)
        cv.addLayout(row_transport)

        row_opts = QHBoxLayout()
        row_opts.setSpacing(12)

        lbl_spd = QLabel("Tipp-Tempo (Langsam ↔ Schnell):")
        lbl_spd.setProperty("class", "h3")
        self.sld_speed = QSlider(Qt.Orientation.Horizontal)
        self.sld_speed.setRange(40, 260)
        self.sld_speed.setValue(130)
        self.sld_speed.setFixedWidth(210)
        self.sld_speed.valueChanged.connect(self._on_speed_changed)
        self.lbl_speed_val = QLabel("130 ms / Zeichen")
        self.lbl_speed_val.setProperty("class", "badgeNeutral")

        self.chk_loop = QCheckBox("🔁 Schleife (Wiederholen)")
        self.chk_latin_type = QCheckBox("Umschrift parallel mit-tippen")
        self.chk_latin_type.setChecked(True)

        row_opts.addWidget(lbl_spd)
        row_opts.addWidget(self.sld_speed)
        row_opts.addWidget(self.lbl_speed_val)
        row_opts.addStretch(1)
        row_opts.addWidget(self.chk_latin_type)
        row_opts.addWidget(self.chk_loop)
        cv.addLayout(row_opts)
        root.addWidget(ctrl)

        # ==================== LOWER STAGE: COMPUTER AUTO-TYPING TERMINAL ====================
        term = QFrame()
        term.setProperty("class", "terminalBox")
        tl = QVBoxLayout(term)
        tl.setContentsMargins(18, 12, 18, 14)
        tl.setSpacing(8)

        t_hdr = QHBoxLayout()
        dots = QLabel("●  ●  ●")
        dots.setStyleSheet("color: #6366F1; font-size: 12px; background: transparent;")
        t_lbl = QLabel("COMPUTERSCHREIBWEISE · LANGSAMES AUTO-EINTIPPEN")
        t_lbl.setStyleSheet("color: #A5B4FC; font-weight: 800; font-size: 11px; letter-spacing: 0.5px; background: transparent;")
        self.lbl_live_key = QLabel("Taste: —")
        self.lbl_live_key.setStyleSheet(
            "background: #1E1F3B; color: #FDE68A; border: 1px solid #4338CA; "
            "border-radius: 8px; padding: 2px 10px; font-weight: 700; font-size: 12px;"
        )
        t_hdr.addWidget(dots)
        t_hdr.addWidget(t_lbl)
        t_hdr.addStretch(1)
        t_hdr.addWidget(self.lbl_live_key)
        tl.addLayout(t_hdr)

        self.lbl_typed_ar = QLabel("▌")
        self.lbl_typed_ar.setFont(QFont("Amiri", 26, QFont.Weight.Bold))
        self.lbl_typed_ar.setStyleSheet("color: #F9FAFB; background: transparent; padding: 6px 4px;")
        self.lbl_typed_ar.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.lbl_typed_ar.setWordWrap(True)
        self.lbl_typed_ar.setMinimumHeight(64)
        tl.addWidget(self.lbl_typed_ar)

        self.lbl_typed_lat = QLabel("")
        self.lbl_typed_lat.setFont(QFont("DejaVu Sans Mono", 12))
        self.lbl_typed_lat.setStyleSheet("color: #93C5FD; background: transparent; padding: 2px 4px;")
        self.lbl_typed_lat.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_typed_lat.setWordWrap(True)
        tl.addWidget(self.lbl_typed_lat)

        # Live Illuminating Visual Arabic PC Keyboard Strip
        kb_frame = QFrame()
        kb_frame.setStyleSheet("background: #111827; border: 1px solid #30363D; border-radius: 12px;")
        kbl = QVBoxLayout(kb_frame)
        kbl.setContentsMargins(10, 8, 10, 8)
        kbl.setSpacing(5)
        for row_keys in AR_KB_ROWS:
            r_lay = QHBoxLayout()
            r_lay.setSpacing(5)
            r_lay.addStretch(1)
            for k in row_keys:
                key_lbl = QLabel(k)
                key_lbl.setFont(QFont("Amiri", 13, QFont.Weight.Bold))
                key_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                key_lbl.setFixedSize(44, 34)
                key_lbl.setStyleSheet(self._key_style(active=False))
                r_lay.addWidget(key_lbl)
                self._kb_buttons[k] = key_lbl
            r_lay.addStretch(1)
            kbl.addLayout(r_lay)

        # Spacebar row
        sp_row = QHBoxLayout()
        sp_row.addStretch(1)
        sp_key = QLabel("مَسَافَة · Leertaste")
        sp_key.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sp_key.setFixedSize(260, 26)
        sp_key.setStyleSheet(self._key_style(active=False))
        self._kb_buttons[" "] = sp_key
        sp_row.addWidget(sp_key)
        sp_row.addStretch(1)
        kbl.addLayout(sp_row)
        tl.addWidget(kb_frame)
        root.addWidget(term, 1)

        # ==================== SELF-TYPING PRACTICE STRIP ====================
        prac = QFrame()
        prac.setProperty("class", "card")
        pl = QHBoxLayout(prac)
        pl.setContentsMargins(14, 8, 14, 8)
        pl.setSpacing(10)
        p_lbl = QLabel("✍️ Selbst mittippen:")
        p_lbl.setProperty("class", "h3")
        self.inp_practice = QLineEdit()
        self.inp_practice.setFont(QFont("Amiri", 15))
        self.inp_practice.setPlaceholderText("Tippe den Satz selbst mit (Arabisch) — sofortiges Feedback…")
        self.inp_practice.textChanged.connect(self._check_practice_input)
        self.lbl_prac_fb = QLabel("Bereit")
        self.lbl_prac_fb.setProperty("class", "badgeNeutral")
        btn_close = QPushButton("Schließen")
        btn_close.setProperty("class", "secondaryBtn")
        btn_close.clicked.connect(self.close)
        pl.addWidget(p_lbl)
        pl.addWidget(self.inp_practice, 1)
        pl.addWidget(self.lbl_prac_fb)
        pl.addWidget(btn_close)
        root.addWidget(prac)

    def _key_style(self, *, active: bool) -> str:
        if active:
            return (
                "background: #F59E0B; color: #0D1117; border: 2px solid #FEF3C7; "
                "border-radius: 7px; font-weight: 800;"
            )
        return (
            "background: #1F2937; color: #E5E7EB; border: 1px solid #374151; "
            "border-radius: 7px;"
        )

    def _highlight_kb_key(self, ch: str) -> None:
        if self._active_kb_key and self._active_kb_key in self._kb_buttons:
            self._kb_buttons[self._active_kb_key].setStyleSheet(self._key_style(active=False))
        base = _base_key_char(ch)
        if base in self._kb_buttons:
            self._kb_buttons[base].setStyleSheet(self._key_style(active=True))
            self._active_kb_key = base
            lbl = "Leertaste" if base == " " else f"«{base}»"
            self.lbl_live_key.setText(f"Taste: {lbl}")
        else:
            self._active_kb_key = ""

    # ------------------------------------------------------------------ Source Loading
    def _select_initial_source(self, source_key: str, item_id: str) -> None:
        idx = self.cmb_source.findData(source_key)
        self.cmb_source.blockSignals(True)
        self.cmb_source.setCurrentIndex(max(0, idx))
        self.cmb_source.blockSignals(False)
        self._on_source_changed()
        if item_id:
            i_idx = self.cmb_item.findData(item_id)
            if i_idx >= 0:
                self.cmb_item.setCurrentIndex(i_idx)

    def _on_source_changed(self) -> None:
        self.stop_playback()
        src = self.cmb_source.currentData() or "levelc"
        self.custom_frame.setVisible(src == "custom")
        self.cmb_item.setVisible(src != "custom")
        self._items_map = []

        self.cmb_item.blockSignals(True)
        self.cmb_item.clear()
        if src == "levelc":
            for ch in self.store.get_levelc_ibnaqil().get("chapters", []):
                self._items_map.append(ch)
                self.cmb_item.addItem(f"#{ch['number']:02d} · {ch['title_ar']} — {ch['title_de']}", ch["id"])
        elif src == "levelb":
            for an in self.store.get_levelb_nasreddin().get("anecdotes", []):
                self._items_map.append(an)
                self.cmb_item.addItem(f"#{an['number']:02d} · {an['title_de']} ({an['title_ar']})", an["id"])
        elif src == "level2":
            for st in self.store.get_level2_stories().get("stories", []):
                self._items_map.append(st)
                self.cmb_item.addItem(f"#{st['number']:03d} · {st['title_de']} ({st['title_ar']})", st["id"])
        self.cmb_item.blockSignals(False)

        if src == "custom":
            self._load_custom_lines()
        else:
            self._on_item_changed()

    def _load_custom_lines(self) -> None:
        raw = self.inp_custom.toPlainText().strip()
        lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
        self._sentences = [
            {"ar": ln, "latin": "", "de": "Eigener arabischer Text", "badge": f"Eigener Satz {i + 1}"}
            for i, ln in enumerate(lines)
        ] or [{"ar": "السَّلَامُ عَلَيْكُمْ", "latin": "As-salāmu ʿalaykum", "de": "Friede sei mit euch", "badge": "Beispiel"}]
        self._sent_idx = 0
        self._load_current_sentence()

    def _on_item_changed(self) -> None:
        self.stop_playback()
        row = self.cmb_item.currentIndex()
        src = self.cmb_source.currentData() or "levelc"
        if not (0 <= row < len(self._items_map)):
            return
        item = self._items_map[row]
        sents: list[dict[str, str]] = []

        if src == "levelc":
            for i, vs in enumerate(item.get("verses", []), 1):
                sents.append(
                    {
                        "ar": vs["ar_full"],
                        "latin": vs.get("latin", ""),
                        "de": vs.get("de", ""),
                        "badge": f"Alfiyyat Ibn Mālik · Kap. #{item['number']:02d} · Vers {i} · بَحْرُ الرَّجَزِ",
                    }
                )
            for i, sh in enumerate(item.get("shawahid", []), 1):
                sents.append(
                    {
                        "ar": sh["ar"],
                        "latin": sh.get("latin", ""),
                        "de": sh.get("de", ""),
                        "badge": f"Ibn ʿAqīl Schāhid {i} · #{item['number']:02d} {item['title_de']}",
                    }
                )
        elif src == "levelb":
            for i, s in enumerate(item.get("sentences", []), 1):
                sents.append(
                    {
                        "ar": s["ar"],
                        "latin": s.get("latin", ""),
                        "de": s.get("de", ""),
                        "badge": f"Mullah Nasreddin #{item['number']:02d} · Satz {i}",
                    }
                )
            moral = item.get("moral") or {}
            if moral.get("ar"):
                sents.append(
                    {
                        "ar": moral["ar"],
                        "latin": moral.get("latin", ""),
                        "de": moral.get("de", ""),
                        "badge": f"★ Pointe · Nasreddin #{item['number']:02d}",
                    }
                )
        elif src == "level2":
            for i, s in enumerate(item.get("sentences", []), 1):
                sents.append(
                    {
                        "ar": s["ar"],
                        "latin": s.get("latin", ""),
                        "de": s.get("de", ""),
                        "badge": f"Stufe 2 · Dialog #{item['number']:03d} · Satz {i}",
                    }
                )
            prov = item.get("proverb") or {}
            if prov.get("ar"):
                sents.append(
                    {
                        "ar": prov["ar"],
                        "latin": prov.get("latin", ""),
                        "de": prov.get("de", ""),
                        "badge": f"★ Berühmter Spruch · #{item['number']:03d}",
                    }
                )

        self._sentences = sents
        self._sent_idx = 0
        self._load_current_sentence()

    # ------------------------------------------------------------------ Playback & Slow Auto-Typing
    def _load_current_sentence(self) -> None:
        if not self._sentences:
            return
        self._sent_idx = max(0, min(self._sent_idx, len(self._sentences) - 1))
        s = self._sentences[self._sent_idx]

        self.lbl_counter.setText(f"Satz {self._sent_idx + 1} / {len(self._sentences)}")
        self.lbl_stage_badge.setText(s.get("badge", ""))
        self.lbl_target_ar.setText(s["ar"])
        self.lbl_target_lat.setText(s.get("latin", ""))
        self.lbl_target_de.setText(s.get("de", ""))
        self.bar_seq.setRange(0, max(1, len(self._sentences)))
        self.bar_seq.setValue(self._sent_idx + 1)

        self._ar_target = s["ar"]
        self._lat_target = s.get("latin", "")
        self._ar_pos = 0
        self._lat_pos = 0
        self.lbl_typed_ar.setText("▌")
        self.lbl_typed_lat.setText("")
        self._highlight_kb_key("")
        self.lbl_live_key.setText("Taste: —")
        self.inp_practice.clear()
        self.lbl_prac_fb.setText("Bereit")
        self.lbl_prac_fb.setProperty("class", "badgeNeutral")
        self.lbl_prac_fb.style().unpolish(self.lbl_prac_fb)
        self.lbl_prac_fb.style().polish(self.lbl_prac_fb)

    def _step_sentence(self, delta: int) -> None:
        if not self._sentences:
            return
        was_running = self._type_timer.isActive()
        self.stop_playback()
        self._sent_idx = (self._sent_idx + delta) % len(self._sentences)
        self._load_current_sentence()
        if was_running:
            self.start_playback(with_audio=self._with_audio, auto_advance=self._auto_advance)

    def start_playback(self, *, with_audio: bool = True, auto_advance: bool = True) -> None:
        if not self._sentences:
            return
        self._next_pause_timer.stop()
        self._with_audio = with_audio
        self._auto_advance = auto_advance
        self._paused = False
        self.btn_pause.setText("⏸ Pause")

        self._ar_pos = 0
        self._lat_pos = 0
        self._type_timer.setInterval(self.sld_speed.value())
        self._type_timer.start()
        if with_audio and self._ar_target:
            self.audio.play_arabic(self._ar_target)

    def _toggle_pause(self) -> None:
        if self._type_timer.isActive():
            self._type_timer.stop()
            self._next_pause_timer.stop()
            self._paused = True
            self.btn_pause.setText("▶ Weiter")
        elif self._paused and self._ar_pos < len(self._ar_target):
            self._paused = False
            self.btn_pause.setText("⏸ Pause")
            self._type_timer.start()

    def stop_playback(self) -> None:
        self._type_timer.stop()
        self._next_pause_timer.stop()
        self._paused = False
        self.btn_pause.setText("⏸ Pause")
        self._highlight_kb_key("")

    def _on_speed_changed(self, val: int) -> None:
        self.lbl_speed_val.setText(f"{val} ms / Zeichen")
        self._type_timer.setInterval(val)

    def _tick_typewriter(self) -> None:
        if not self._ar_target:
            self.stop_playback()
            return

        if self._ar_pos < len(self._ar_target):
            ch = self._ar_target[self._ar_pos]
            self._ar_pos += 1
            # Include trailing combining vowel marks right with their base consonant
            while self._ar_pos < len(self._ar_target) and "\u064b" <= self._ar_target[self._ar_pos] <= "\u065f":
                self._ar_pos += 1
            self._highlight_kb_key(ch)

            # Proportionally advance Latin computer spelling underneath
            if self.chk_latin_type.isChecked() and self._lat_target:
                ratio = self._ar_pos / max(1, len(self._ar_target))
                self._lat_pos = min(len(self._lat_target), int(round(ratio * len(self._lat_target))))
            self._refresh_typed_labels()
        else:
            self._type_timer.stop()
            self._highlight_kb_key("")
            self.lbl_typed_ar.setText(f"{self._ar_target}   ✓")
            if self.chk_latin_type.isChecked() and self._lat_target:
                self.lbl_typed_lat.setText(self._lat_target)
            if self._auto_advance:
                self._next_pause_timer.start(1600)

    def _advance_after_sentence(self) -> None:
        if not self._sentences:
            return
        if self._sent_idx + 1 < len(self._sentences):
            self._sent_idx += 1
            self._load_current_sentence()
            self.start_playback(with_audio=self._with_audio, auto_advance=True)
        elif self.chk_loop.isChecked():
            self._sent_idx = 0
            self._load_current_sentence()
            self.start_playback(with_audio=self._with_audio, auto_advance=True)

    def _blink_cursor(self) -> None:
        self._cursor_on = not self._cursor_on
        if self._type_timer.isActive() or self._ar_pos < len(self._ar_target):
            self._refresh_typed_labels()

    def _refresh_typed_labels(self) -> None:
        cur = "▌" if self._cursor_on else " "
        self.lbl_typed_ar.setText(f"{self._ar_target[:self._ar_pos]}{cur}")
        if self.chk_latin_type.isChecked() and self._lat_target:
            self.lbl_typed_lat.setText(f"{self._lat_target[:self._lat_pos]}{cur}")
        else:
            self.lbl_typed_lat.setText("")

    def _check_practice_input(self, txt: str) -> None:
        if not txt.strip():
            self.lbl_prac_fb.setText("Bereit")
            self.lbl_prac_fb.setProperty("class", "badgeNeutral")
        elif _norm_cmp(txt) == _norm_cmp(self._ar_target):
            self.lbl_prac_fb.setText("✓ Exakt richtig!")
            self.lbl_prac_fb.setProperty("class", "badgeTeal")
        elif _norm_cmp(self._ar_target).startswith(_norm_cmp(txt)):
            pct = int(round(len(_norm_cmp(txt)) / max(1, len(_norm_cmp(self._ar_target))) * 100))
            self.lbl_prac_fb.setText(f"✓ Weiter so… {pct} %")
            self.lbl_prac_fb.setProperty("class", "badgeIndigo")
        else:
            self.lbl_prac_fb.setText("Prüfe Schreibweise")
            self.lbl_prac_fb.setProperty("class", "badgeCedar")
        self.lbl_prac_fb.style().unpolish(self.lbl_prac_fb)
        self.lbl_prac_fb.style().polish(self.lbl_prac_fb)

    def closeEvent(self, event) -> None:
        self.stop_playback()
        self._cursor_timer.stop()
        super().closeEvent(event)
