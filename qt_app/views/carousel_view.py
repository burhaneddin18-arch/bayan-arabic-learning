"""View 2: Grand Large-Image Carousel (Hören · Sehen · Sprechen / الاستماع · المشاهدة · النطق)."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.models import CarouselFilterRequest, ProgressUpdateRequest
from qt_app.i18n import highlight_arabic_html, tr
from qt_app.widgets import MediaImageWidget


class CarouselView(QWidget):
    """Module 2: Large-image carousel with Letter, Word, Statement ('Aussage'), and Hören-Sehen-Sprechen."""

    jump_to_articulation = Signal(str)
    progress_changed = Signal()

    def __init__(self, store, audio, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"
        self.cards: list[dict[str, Any]] = []
        self.index = 0
        self.highlight_enabled = True

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(12)

        # Top Filter Row
        top_row = QHBoxLayout()
        title_box = QVBoxLayout()
        self.lbl_title = QLabel()
        self.lbl_title.setProperty("class", "h1")
        self.lbl_summary = QLabel()
        self.lbl_summary.setProperty("class", "muted")
        title_box.addWidget(self.lbl_title)
        title_box.addWidget(self.lbl_summary)
        top_row.addLayout(title_box, 1)

        self.cmb_letter = QComboBox()
        self.cmb_pos = QComboBox()
        self.cmb_vowel = QComboBox()
        self.btn_reset = QPushButton()
        self.btn_reset.setProperty("class", "secondaryBtn")

        self.cmb_letter.currentIndexChanged.connect(self._on_quick_filter)
        self.cmb_pos.currentIndexChanged.connect(self._on_quick_filter)
        self.cmb_vowel.currentIndexChanged.connect(self._on_quick_filter)
        self.btn_reset.clicked.connect(self._reset_filters)

        top_row.addWidget(self.cmb_letter)
        top_row.addWidget(self.cmb_pos)
        top_row.addWidget(self.cmb_vowel)
        top_row.addWidget(self.btn_reset)
        root.addLayout(top_row)

        # Main Hero Card Stage
        stage_card = QFrame()
        stage_card.setProperty("class", "card")
        stage_lay = QHBoxLayout(stage_card)
        stage_lay.setContentsMargins(18, 16, 18, 16)
        stage_lay.setSpacing(20)

        # Left Visual Column (Large 4:3 Image + Badges + Prev/Next)
        vis_col = QVBoxLayout()
        vis_col.setSpacing(10)

        badge_row = QHBoxLayout()
        self.lbl_pos_badge = QLabel()
        self.lbl_pos_badge.setProperty("class", "badgeCedar")
        self.lbl_vowel_badge = QLabel()
        self.lbl_vowel_badge.setProperty("class", "badgeTeal")
        self.btn_letter_medallion = QPushButton("ا · Alif")
        self.btn_letter_medallion.setProperty("class", "secondaryBtn")
        self.btn_letter_medallion.clicked.connect(self._jump_to_letter)
        self.btn_fullscreen = QPushButton()
        self.btn_fullscreen.setProperty("class", "secondaryBtn")
        self.btn_fullscreen.clicked.connect(self._open_fullscreen)

        badge_row.addWidget(self.lbl_pos_badge)
        badge_row.addWidget(self.lbl_vowel_badge)
        badge_row.addStretch()
        badge_row.addWidget(self.btn_letter_medallion)
        badge_row.addWidget(self.btn_fullscreen)
        vis_col.addLayout(badge_row)

        self.hero_img = MediaImageWidget(radius=16)
        self.hero_img.setMinimumSize(460, 325)
        self.hero_img.clicked.connect(self._open_fullscreen)
        vis_col.addWidget(self.hero_img, 1)

        nav_row = QHBoxLayout()
        self.btn_prev = QPushButton()
        self.btn_prev.setProperty("class", "secondaryBtn")
        self.btn_prev.clicked.connect(lambda: self.step(-1))

        self.lbl_counter = QLabel("1 / 84")
        self.lbl_counter.setStyleSheet("font-weight: 700;")
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)

        self.btn_master_word = QPushButton()
        self.btn_master_word.setProperty("class", "secondaryBtn")
        self.btn_master_word.clicked.connect(self._toggle_master_word)

        self.btn_next = QPushButton()
        self.btn_next.setProperty("class", "primaryBtn")
        self.btn_next.clicked.connect(lambda: self.step(1))

        nav_row.addWidget(self.btn_prev)
        nav_row.addWidget(self.lbl_counter)
        nav_row.addWidget(self.progress_bar, 1)
        nav_row.addWidget(self.btn_master_word)
        nav_row.addWidget(self.btn_next)
        vis_col.addLayout(nav_row)
        stage_lay.addLayout(vis_col, 12)

        # Right Content Column (Word + Statement 'Aussage' + Hören / Sehen / Sprechen)
        info_col = QVBoxLayout()
        info_col.setSpacing(12)

        self.lbl_word_ar = QLabel()
        self.lbl_word_ar.setProperty("class", "arabicWordBig")
        self.lbl_word_ar.setTextFormat(Qt.TextFormat.RichText)
        self.lbl_word_ar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_word_sub = QLabel()
        self.lbl_word_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_word_sub.setStyleSheet("font-size: 16px; font-weight: 700; color: #0F766E;")

        info_col.addWidget(self.lbl_word_ar)
        info_col.addWidget(self.lbl_word_sub)

        # Statement / Aussage Box
        stmt_box = QFrame()
        stmt_box.setProperty("class", "softBox")
        stmt_lay = QVBoxLayout(stmt_box)
        stmt_lay.setContentsMargins(14, 12, 14, 12)
        stmt_lay.setSpacing(6)

        st_head = QHBoxLayout()
        self.lbl_stmt_kicker = QLabel()
        self.lbl_stmt_kicker.setStyleSheet("font-size: 11px; font-weight: 700; color: #B45309;")
        self.btn_play_stmt = QPushButton()
        self.btn_play_stmt.setProperty("class", "tealBtn")
        self.btn_play_stmt.clicked.connect(self._play_statement)
        st_head.addWidget(self.lbl_stmt_kicker)
        st_head.addStretch()
        st_head.addWidget(self.btn_play_stmt)
        stmt_lay.addLayout(st_head)

        self.lbl_stmt_ar = QLabel()
        self.lbl_stmt_ar.setProperty("class", "arabicSentence")
        self.lbl_stmt_ar.setTextFormat(Qt.TextFormat.RichText)
        self.lbl_stmt_ar.setWordWrap(True)
        self.lbl_stmt_ar.setAlignment(Qt.AlignmentFlag.AlignRight)

        self.lbl_stmt_trans = QLabel()
        self.lbl_stmt_trans.setWordWrap(True)
        self.lbl_stmt_trans.setStyleSheet("color: #57534E; font-size: 13px; font-weight: 600;")

        stmt_lay.addWidget(self.lbl_stmt_ar)
        stmt_lay.addWidget(self.lbl_stmt_trans)
        info_col.addWidget(stmt_box)

        # Tri-Pillar Bar: Hören · Sehen · Sprechen
        # 1. Hören
        hear_row = QHBoxLayout()
        self.lbl_hear = QLabel()
        self.lbl_hear.setStyleSheet("font-weight: 700; color: #0F766E; min-width: 78px;")
        self.btn_play_word = QPushButton()
        self.btn_play_word.setProperty("class", "tealBtn")
        self.btn_play_word.clicked.connect(lambda: self._play_word(False))
        self.btn_play_slow = QPushButton()
        self.btn_play_slow.setProperty("class", "secondaryBtn")
        self.btn_play_slow.clicked.connect(lambda: self._play_word(True))
        hear_row.addWidget(self.lbl_hear)
        hear_row.addWidget(self.btn_play_word)
        hear_row.addWidget(self.btn_play_slow)
        hear_row.addStretch()
        info_col.addLayout(hear_row)

        # 2. Sehen
        see_row = QHBoxLayout()
        self.lbl_see = QLabel()
        self.lbl_see.setStyleSheet("font-weight: 700; color: #B45309; min-width: 78px;")
        self.chk_highlight = QCheckBox()
        self.chk_highlight.setChecked(True)
        self.chk_highlight.toggled.connect(self._toggle_highlight)
        self.btn_toggle_tip = QPushButton()
        self.btn_toggle_tip.setProperty("class", "secondaryBtn")
        self.btn_toggle_tip.clicked.connect(self._toggle_art_drawer)
        see_row.addWidget(self.lbl_see)
        see_row.addWidget(self.chk_highlight)
        see_row.addWidget(self.btn_toggle_tip)
        see_row.addStretch()
        info_col.addLayout(see_row)

        # Collapsible Articulation Tip Drawer
        self.art_drawer = QFrame()
        self.art_drawer.setProperty("class", "hintBox")
        self.art_drawer.setVisible(False)
        ad_lay = QVBoxLayout(self.art_drawer)
        ad_lay.setContentsMargins(10, 8, 10, 8)
        self.lbl_drawer_point = QLabel()
        self.lbl_drawer_point.setStyleSheet("font-weight: 700; color: #0F766E;")
        self.lbl_drawer_howto = QLabel()
        self.lbl_drawer_howto.setWordWrap(True)
        ad_lay.addWidget(self.lbl_drawer_point)
        ad_lay.addWidget(self.lbl_drawer_howto)
        info_col.addWidget(self.art_drawer)

        # 3. Sprechen (Offline Mic Recorder)
        speak_row = QHBoxLayout()
        self.lbl_speak = QLabel()
        self.lbl_speak.setStyleSheet("font-weight: 700; color: #1D4ED8; min-width: 78px;")
        self.btn_record = QPushButton()
        self.btn_record.setProperty("class", "blueBtn")
        self.btn_record.clicked.connect(self._toggle_record)
        self.btn_play_rec = QPushButton()
        self.btn_play_rec.setProperty("class", "secondaryBtn")
        self.btn_play_rec.setEnabled(False)
        self.btn_play_rec.clicked.connect(self.audio.play_last_recording)
        speak_row.addWidget(self.lbl_speak)
        speak_row.addWidget(self.btn_record)
        speak_row.addWidget(self.btn_play_rec)
        speak_row.addStretch()
        info_col.addLayout(speak_row)

        self.lbl_speak_status = QLabel("")
        self.lbl_speak_status.setStyleSheet("color: #1D4ED8; font-size: 12px; font-weight: 600;")
        info_col.addWidget(self.lbl_speak_status)
        info_col.addStretch()
        stage_lay.addLayout(info_col, 10)
        root.addWidget(stage_card, 1)

        # Bottom Visual Filmstrip
        self.film_scroll = QScrollArea()
        self.film_scroll.setWidgetResizable(True)
        self.film_scroll.setFixedHeight(124)
        self.film_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.film_inner = QWidget()
        self.film_layout = QHBoxLayout(self.film_inner)
        self.film_layout.setContentsMargins(2, 2, 2, 2)
        self.film_layout.setSpacing(8)
        self.film_scroll.setWidget(self.film_inner)
        root.addWidget(self.film_scroll)

        self._populate_filters()
        self.load_deck(CarouselFilterRequest())

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self._populate_filters()
        self._apply_labels()
        self._render_card()
        self._render_filmstrip()

    def _apply_labels(self) -> None:
        self.lbl_title.setText(tr(self.lang, "carouselTitle"))
        self.btn_reset.setText(tr(self.lang, "reset"))
        self.btn_prev.setText(tr(self.lang, "prev"))
        self.btn_next.setText(tr(self.lang, "next"))
        self.btn_fullscreen.setText(tr(self.lang, "fullscreen"))
        self.lbl_stmt_kicker.setText(tr(self.lang, "statementTitle"))
        self.btn_play_stmt.setText(tr(self.lang, "listenStatement"))
        self.lbl_hear.setText("● " + tr(self.lang, "hear"))
        self.btn_play_word.setText(tr(self.lang, "listenWord"))
        self.btn_play_slow.setText(tr(self.lang, "listenSlow"))
        self.lbl_see.setText("● " + tr(self.lang, "see"))
        self.chk_highlight.setText(tr(self.lang, "highlightLetter"))
        self.btn_toggle_tip.setText(tr(self.lang, "artTip"))
        self.lbl_speak.setText("● " + tr(self.lang, "speak"))
        self.btn_record.setText(tr(self.lang, "stopRecord" if self.audio.is_recording else "recordVoice"))
        self.btn_play_rec.setText(tr(self.lang, "playRec"))

    def _populate_filters(self) -> None:
        is_ar = self.lang == "ar"
        for cmb in (self.cmb_letter, self.cmb_pos, self.cmb_vowel):
            cmb.blockSignals(True)
            cmb.clear()

        self.cmb_letter.addItem(tr(self.lang, "allLetters"), "")
        for l in self.store.get_template().get("letters", []):
            self.cmb_letter.addItem(f"{l['letter']} · {l['name_ar'] if is_ar else l['name_de']}", l["id"])

        self.cmb_pos.addItem(tr(self.lang, "allPositions"), "")
        self.cmb_pos.addItem(tr(self.lang, "posInitial"), "initial")
        self.cmb_pos.addItem(tr(self.lang, "posMedial"), "medial")
        self.cmb_pos.addItem(tr(self.lang, "posFinal"), "final")

        self.cmb_vowel.addItem(tr(self.lang, "allVowels"), "")
        self.cmb_vowel.addItem(tr(self.lang, "vowelShort"), "kurz")
        self.cmb_vowel.addItem(tr(self.lang, "vowelLong"), "lang")

        for cmb in (self.cmb_letter, self.cmb_pos, self.cmb_vowel):
            cmb.blockSignals(False)

    def _on_quick_filter(self) -> None:
        lid = self.cmb_letter.currentData() or ""
        pos = self.cmb_pos.currentData() or ""
        vow = self.cmb_vowel.currentData() or ""
        req = CarouselFilterRequest(
            letter_ids=[lid] if lid else [],
            positions=[pos] if pos else [],
            vowel_types=[vow] if vow else [],
        )
        self.load_deck(req)

    def _reset_filters(self) -> None:
        for cmb in (self.cmb_letter, self.cmb_pos, self.cmb_vowel):
            cmb.blockSignals(True)
            cmb.setCurrentIndex(0)
            cmb.blockSignals(False)
        self.load_deck(CarouselFilterRequest())

    def load_deck(self, filters: CarouselFilterRequest, jump_word_id: str = "") -> None:
        self.cards = self.store.build_carousel(filters)
        self.index = 0
        if jump_word_id:
            for idx, c in enumerate(self.cards):
                if c["id"] == jump_word_id:
                    self.index = idx
                    break
        self._apply_labels()
        self._render_filmstrip()
        self._render_card()

    def current_card(self) -> dict[str, Any] | None:
        return self.cards[self.index] if self.cards else None

    def step(self, delta: int) -> None:
        if not self.cards:
            return
        self.index = (self.index + delta) % len(self.cards)
        self._render_card()

    def play_active_word(self) -> None:
        self._play_word(None)

    def _play_word(self, force_slow: bool | None) -> None:
        c = self.current_card()
        if c:
            self.audio.play_arabic(c["ar"], c.get("audio_url", ""), slow=force_slow)

    def _play_statement(self) -> None:
        c = self.current_card()
        if c:
            self.audio.play_arabic(c.get("statement_ar") or c["ar"], c.get("statement_audio_url", ""))

    def _toggle_highlight(self, checked: bool) -> None:
        self.highlight_enabled = checked
        self._render_card()

    def _toggle_art_drawer(self) -> None:
        self.art_drawer.setVisible(not self.art_drawer.isVisible())

    def _jump_to_letter(self) -> None:
        c = self.current_card()
        if c and c.get("letter_id") and c["letter_id"] != "pair":
            self.jump_to_articulation.emit(c["letter_id"])

    def _toggle_record(self) -> None:
        now_rec = self.audio.toggle_recording()
        self.btn_record.setProperty("recording", "true" if now_rec else "false")
        self.btn_record.style().unpolish(self.btn_record)
        self.btn_record.style().polish(self.btn_record)
        self.btn_record.setText(tr(self.lang, "stopRecord" if now_rec else "recordVoice"))
        if not now_rec and self.audio.last_recording_path:
            self.btn_play_rec.setEnabled(True)
            self.lbl_speak_status.setText(
                "تمّ التسجيل! اضغط للاستماع والمقارنة." if self.lang == "ar" else "Aufnahme bereit – vergleiche direkt mit dem Original!"
            )

    def _toggle_master_word(self) -> None:
        c = self.current_card()
        if not c:
            return
        prog = self.store.get_progress()
        m_words = set(prog.get("mastered_words", []))
        if c["id"] in m_words:
            m_words.remove(c["id"])
        else:
            m_words.add(c["id"])
        self.store.save_progress(
            ProgressUpdateRequest(
                mastered_letters=prog.get("mastered_letters", []),
                mastered_words=sorted(m_words),
                quiz_correct=prog.get("quiz_correct", 0),
                quiz_total=prog.get("quiz_total", 0),
            )
        )
        self._render_card()
        self.progress_changed.emit()

    def _open_fullscreen(self) -> None:
        c = self.current_card()
        if not c:
            return
        dlg = QDialog(self)
        dlg.setWindowTitle(f"{c['ar']} · {c.get('de', '')}")
        dlg.resize(860, 680)
        lay = QVBoxLayout(dlg)
        img = MediaImageWidget(radius=16)
        img.set_media(c["image_url"])
        lay.addWidget(img, 1)
        cap = QLabel(f"{c['ar']}   —   {c.get('de', '') if self.lang == 'de' else c.get('hint_ar', '')}\n{c.get('statement_ar', '')}")
        cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cap.setFont(QFont("Amiri", 22, QFont.Weight.Bold))
        lay.addWidget(cap)
        dlg.exec()

    def _render_card(self) -> None:
        c = self.current_card()
        is_ar = self.lang == "ar"
        if not c:
            self.lbl_summary.setText("0 Karten")
            return

        total = len(self.cards)
        self.lbl_summary.setText(
            f"{total} بطاقة في العرض الدوّار" if is_ar else f"{total} Lernkarten im Karussell · Großbild, Buchstabe, Wort & Aussage"
        )
        self.hero_img.set_media(c["image_url"])
        self.lbl_pos_badge.setText(c.get("position_label_ar" if is_ar else "position_label_de", ""))
        self.lbl_vowel_badge.setText(tr(self.lang, "vowelLong" if c.get("vowel_type") == "lang" else "vowelShort"))
        lname = c.get("letter_name_ar" if is_ar else "letter_name_de", "")
        self.btn_letter_medallion.setText(f"{c.get('target_letter', 'ا')} · {lname}")

        self.lbl_word_ar.setText(highlight_arabic_html(c["ar"], c.get("target_letter", ""), self.highlight_enabled))
        self.lbl_word_sub.setText(
            f"{c.get('syllables', c['ar'])}  ·  {c.get('hint_ar', '')}"
            if is_ar
            else f"{c.get('latin', '')}  ·  {c.get('de', '')}"
        )

        self.lbl_stmt_ar.setText(highlight_arabic_html(c.get("statement_ar", c["ar"]), c.get("target_letter", ""), self.highlight_enabled))
        self.lbl_stmt_trans.setText("" if is_ar else f"{c.get('statement_latin', '')}\n{c.get('statement_de', '')}".strip())

        self.lbl_drawer_point.setText(c.get("articulation_point_ar" if is_ar else "articulation_point_de", ""))
        self.lbl_drawer_howto.setText(c.get("how_to_ar" if is_ar else "how_to_de", ""))

        self.lbl_counter.setText(f"{self.index + 1} / {total}")
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(self.index + 1)

        m_words = set(self.store.get_progress().get("mastered_words", []))
        is_m = c["id"] in m_words
        self.btn_master_word.setText(tr(self.lang, "masterYes" if is_m else "masterNo"))
        self.btn_master_word.setProperty("class", "tealBtn" if is_m else "secondaryBtn")
        self.btn_master_word.style().unpolish(self.btn_master_word)
        self.btn_master_word.style().polish(self.btn_master_word)

    def _render_filmstrip(self) -> None:
        while self.film_layout.count():
            item = self.film_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        is_ar = self.lang == "ar"
        for idx, c in enumerate(self.cards[:40]):  # Cap fast strip at 40 thumbnails
            box = QFrame()
            box.setProperty("class", "card")
            box.setFixedSize(116, 108)
            bl = QVBoxLayout(box)
            bl.setContentsMargins(5, 5, 5, 4)
            bl.setSpacing(2)
            thumb = MediaImageWidget(radius=8)
            thumb.setFixedSize(104, 62)
            thumb.set_media(c["image_url"])
            thumb.clicked.connect(lambda i=idx: self._jump_idx(i))
            cap = QLabel(f"{c['ar']} · {c.get('position_label_ar' if is_ar else 'de', '')}")
            cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cap.setStyleSheet("font-size: 11px; font-weight: 600;")
            bl.addWidget(thumb)
            bl.addWidget(cap)
            self.film_layout.addWidget(box)
        self.film_layout.addStretch()

    def _jump_idx(self, idx: int) -> None:
        self.index = idx
        self._render_card()
