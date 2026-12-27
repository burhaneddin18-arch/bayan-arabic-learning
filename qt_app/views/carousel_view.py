"""View 2: Grand Large-Image Carousel (Hören · Sehen · Sprechen) — Short Vowels FIRST -> Long Vowels SECOND + Auto-Sound + Internet Photo Refresh."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt, QThread, QTimer, Signal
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
from qt_app.internet_images import fetch_photo_for_word_label
from qt_app.widgets import MediaImageWidget

ROOT = Path(__file__).resolve().parent.parent.parent
IMG_DIR = ROOT / "static" / "media" / "images"


class _InternetPhotoWorker(QThread):
    """Background worker fetching a matching photo from Wikipedia / Wikimedia Commons without blocking Qt UI."""

    finished_fetch = Signal(str, bool, str)  # (word_id, success, new_url_or_msg)

    def __init__(self, word_id: str, de_label: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.word_id = word_id
        self.de_label = de_label

    def run(self) -> None:
        dest = IMG_DIR / f"{self.word_id}.jpg"
        res = fetch_photo_for_word_label(self.de_label, dest)
        if res:
            self.finished_fetch.emit(self.word_id, True, f"/static/media/images/{self.word_id}.jpg")
        else:
            self.finished_fetch.emit(self.word_id, False, "Kein passendes Bild gefunden.")


class CarouselView(QWidget):
    """Module 2: Large-image carousel ordered Short Vowels -> Long Vowels with Auto-Sound, Click-to-Hear & Internet Photos."""

    jump_to_articulation = Signal(str)
    back_to_tableau = Signal()
    progress_changed = Signal()

    def __init__(self, store, audio, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"
        self.cards: list[dict[str, Any]] = []
        self.index = 0
        self.highlight_enabled = True
        self.auto_sound = True
        self._photo_worker: _InternetPhotoWorker | None = None
        self._film_cards: list[QFrame] = []

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 12, 18, 12)
        root.setSpacing(10)

        # ==================== TOP FILTER ROW ====================
        top_row = QHBoxLayout()
        top_row.setSpacing(8)

        self.btn_back_tableau = QPushButton("← Buchstaben-Tablo")
        self.btn_back_tableau.setProperty("class", "indigoBtn")
        self.btn_back_tableau.clicked.connect(self.back_to_tableau.emit)
        top_row.addWidget(self.btn_back_tableau)

        title_box = QVBoxLayout()
        title_box.setSpacing(1)
        self.lbl_title = QLabel()
        self.lbl_title.setProperty("class", "h2")
        self.lbl_summary = QLabel()
        self.lbl_summary.setProperty("class", "muted")
        title_box.addWidget(self.lbl_title)
        title_box.addWidget(self.lbl_summary)
        top_row.addLayout(title_box, 1)

        self.chk_auto_sound = QCheckBox("🔊 Auto-Sound")
        self.chk_auto_sound.setChecked(True)
        self.chk_auto_sound.setToolTip("Spielt bei jedem Bild im Karussell automatisch die arabische Aussprache ab")
        self.chk_auto_sound.toggled.connect(self._on_auto_sound_toggled)

        self.cmb_letter = QComboBox()
        self.cmb_pos = QComboBox()
        self.cmb_vowel = QComboBox()
        self.btn_reset = QPushButton()
        self.btn_reset.setProperty("class", "secondaryBtn")

        self.cmb_letter.currentIndexChanged.connect(self._on_quick_filter)
        self.cmb_pos.currentIndexChanged.connect(self._on_quick_filter)
        self.cmb_vowel.currentIndexChanged.connect(self._on_quick_filter)
        self.btn_reset.clicked.connect(self._reset_filters)

        top_row.addWidget(self.chk_auto_sound)
        top_row.addWidget(self.cmb_letter)
        top_row.addWidget(self.cmb_pos)
        top_row.addWidget(self.cmb_vowel)
        top_row.addWidget(self.btn_reset)
        root.addLayout(top_row)

        # ==================== SHORT -> LONG VOWEL PROGRESSION STRIP ====================
        self.vowel_strip = QFrame()
        self.vowel_strip.setProperty("class", "softBox")
        self.vowel_strip_lay = QHBoxLayout(self.vowel_strip)
        self.vowel_strip_lay.setContentsMargins(12, 6, 12, 6)
        self.vowel_strip_lay.setSpacing(6)
        root.addWidget(self.vowel_strip)

        # ==================== MAIN HERO CARD STAGE ====================
        stage_card = QFrame()
        stage_card.setProperty("class", "carouselHero")
        stage_lay = QHBoxLayout(stage_card)
        stage_lay.setContentsMargins(18, 14, 18, 14)
        stage_lay.setSpacing(20)

        # Left Visual Column (Large 4:3 Image + Badges + Prev/Next)
        vis_col = QVBoxLayout()
        vis_col.setSpacing(9)

        badge_row = QHBoxLayout()
        badge_row.setSpacing(6)
        self.lbl_vowel_badge = QLabel()
        self.lbl_vowel_badge.setProperty("class", "badgeTeal")
        self.lbl_pos_badge = QLabel()
        self.lbl_pos_badge.setProperty("class", "badgeCedar")
        self.btn_letter_medallion = QPushButton("ا · Alif")
        self.btn_letter_medallion.setProperty("class", "secondaryBtn")
        self.btn_letter_medallion.clicked.connect(self._jump_to_letter)
        self.btn_fetch_img = QPushButton("🌐 Bild aus Internet")
        self.btn_fetch_img.setProperty("class", "secondaryBtn")
        self.btn_fetch_img.setToolTip("Passendes Foto aus dem Internet (Wikipedia / Wikimedia Commons) laden")
        self.btn_fetch_img.clicked.connect(self._fetch_internet_image_for_current)
        self.btn_fullscreen = QPushButton()
        self.btn_fullscreen.setProperty("class", "secondaryBtn")
        self.btn_fullscreen.clicked.connect(self._open_fullscreen)

        badge_row.addWidget(self.lbl_vowel_badge)
        badge_row.addWidget(self.lbl_pos_badge)
        badge_row.addStretch()
        badge_row.addWidget(self.btn_letter_medallion)
        badge_row.addWidget(self.btn_fetch_img)
        badge_row.addWidget(self.btn_fullscreen)
        vis_col.addLayout(badge_row)

        self.hero_img = MediaImageWidget(radius=16)
        self.hero_img.setMinimumSize(480, 325)
        self.hero_img.setToolTip("🔊 Auf das Bild drücken, um die arabische Aussprache zu hören")
        # Clicking the big image plays its pronunciation immediately!
        self.hero_img.clicked.connect(self.play_active_word)
        vis_col.addWidget(self.hero_img, 1)

        nav_row = QHBoxLayout()
        nav_row.setSpacing(8)
        self.btn_prev = QPushButton()
        self.btn_prev.setProperty("class", "secondaryBtn")
        self.btn_prev.clicked.connect(lambda: self.step(-1))

        self.lbl_counter = QLabel("1 / 91")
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
        stage_lay.addLayout(vis_col, 13)

        # Right Content Column (Word + Statement 'Aussage' + Hören / Sehen / Sprechen)
        info_col = QVBoxLayout()
        info_col.setSpacing(10)

        self.lbl_word_ar = QLabel()
        self.lbl_word_ar.setProperty("class", "arabicWordBig")
        self.lbl_word_ar.setTextFormat(Qt.TextFormat.RichText)
        self.lbl_word_ar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_word_ar.setCursor(Qt.CursorShape.PointingHandCursor)

        self.lbl_word_sub = QLabel()
        self.lbl_word_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_word_sub.setStyleSheet("font-size: 16px; font-weight: 700; color: #0F766E;")

        info_col.addWidget(self.lbl_word_ar)
        info_col.addWidget(self.lbl_word_sub)

        # Statement / Aussage Box
        stmt_box = QFrame()
        stmt_box.setProperty("class", "softBox")
        stmt_lay = QVBoxLayout(stmt_box)
        stmt_lay.setContentsMargins(14, 10, 14, 10)
        stmt_lay.setSpacing(5)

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
        self.lbl_stmt_trans.setProperty("class", "muted")
        self.lbl_stmt_trans.setStyleSheet("font-size: 13px; font-weight: 600;")

        stmt_lay.addWidget(self.lbl_stmt_ar)
        stmt_lay.addWidget(self.lbl_stmt_trans)
        info_col.addWidget(stmt_box)

        # Tri-Pillar Bar: Hören · Sehen · Sprechen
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
        stage_lay.addLayout(info_col, 9)
        root.addWidget(stage_card, 1)

        # ==================== BOTTOM VISUAL FILMSTRIP (KURZ -> LANG) ====================
        self.film_scroll = QScrollArea()
        self.film_scroll.setWidgetResizable(True)
        self.film_scroll.setFixedHeight(126)
        self.film_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.film_inner = QWidget()
        self.film_layout = QHBoxLayout(self.film_inner)
        self.film_layout.setContentsMargins(2, 2, 2, 2)
        self.film_layout.setSpacing(8)
        self.film_scroll.setWidget(self.film_inner)
        root.addWidget(self.film_scroll)

        self._populate_filters()
        self.load_deck(CarouselFilterRequest(), auto_play=False)

    # ------------------------------------------------------------------ Language & Labels
    def set_language(self, lang: str) -> None:
        self.lang = lang
        self._populate_filters()
        self._apply_labels()
        self._render_card()
        self._render_filmstrip()

    def _apply_labels(self) -> None:
        is_ar = self.lang == "ar"
        self.btn_back_tableau.setText("لَوْحَةُ الحُرُوفِ →" if is_ar else "← Buchstaben-Tablo")
        self.chk_auto_sound.setText("🔊 صوت تلقائي" if is_ar else "🔊 Auto-Sound")
        self.btn_fetch_img.setText("🌐 صورة من الإنترنت" if is_ar else "🌐 Bild aus Internet")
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

    def _on_auto_sound_toggled(self, checked: bool) -> None:
        self.auto_sound = checked

    def _populate_filters(self) -> None:
        is_ar = self.lang == "ar"
        cur_letter = self.cmb_letter.currentData() if self.cmb_letter.count() else ""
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

        if cur_letter:
            idx = self.cmb_letter.findData(cur_letter)
            if idx >= 0:
                self.cmb_letter.setCurrentIndex(idx)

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
        self.load_deck(req, auto_play=bool(lid))

    def _reset_filters(self) -> None:
        for cmb in (self.cmb_letter, self.cmb_pos, self.cmb_vowel):
            cmb.blockSignals(True)
            cmb.setCurrentIndex(0)
            cmb.blockSignals(False)
        self.load_deck(CarouselFilterRequest(), auto_play=False)

    # ------------------------------------------------------------------ Deck Loading & Navigation
    def load_deck(
        self,
        filters: CarouselFilterRequest,
        jump_word_id: str = "",
        *,
        auto_play: bool = False,
    ) -> None:
        self.cards = self.store.build_carousel(filters)
        self.index = 0
        if jump_word_id:
            for idx, c in enumerate(self.cards):
                if c["id"] == jump_word_id:
                    self.index = idx
                    break

        # Keep letter dropdown in sync when launched from Big Letter Tableau
        if len(filters.letter_ids) == 1:
            self.cmb_letter.blockSignals(True)
            pos = self.cmb_letter.findData(filters.letter_ids[0])
            if pos >= 0:
                self.cmb_letter.setCurrentIndex(pos)
            self.cmb_letter.blockSignals(False)
        elif not filters.letter_ids:
            self.cmb_letter.blockSignals(True)
            self.cmb_letter.setCurrentIndex(0)
            self.cmb_letter.blockSignals(False)

        self._apply_labels()
        self._render_filmstrip()
        self._render_card()
        if auto_play and self.auto_sound and self.cards:
            QTimer.singleShot(140, self.play_active_word)

    def current_card(self) -> dict[str, Any] | None:
        return self.cards[self.index] if self.cards else None

    def step(self, delta: int) -> None:
        if not self.cards:
            return
        self.index = (self.index + delta) % len(self.cards)
        self._render_card()
        self._update_filmstrip_active()
        if self.auto_sound:
            QTimer.singleShot(90, self.play_active_word)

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

    # ------------------------------------------------------------------ Live Internet Photo Refresh
    def _fetch_internet_image_for_current(self) -> None:
        c = self.current_card()
        if not c or (self._photo_worker and self._photo_worker.isRunning()):
            return
        self.btn_fetch_img.setEnabled(False)
        self.btn_fetch_img.setText("⏳ Lädt Foto…" if self.lang == "de" else "⏳ جارٍ التحميل…")
        self._photo_worker = _InternetPhotoWorker(c["id"], c.get("de", "") or c.get("latin", ""), self)
        self._photo_worker.finished_fetch.connect(self._on_internet_photo_done)
        self._photo_worker.start()

    def _on_internet_photo_done(self, word_id: str, ok: bool, info: str) -> None:
        self.btn_fetch_img.setEnabled(True)
        self.btn_fetch_img.setText("🌐 صورة من الإنترنت" if self.lang == "ar" else "🌐 Bild aus Internet")
        if ok:
            # Update in-memory cards and refresh display
            for card in self.cards:
                if card["id"] == word_id:
                    card["image_url"] = info
            self._render_card()
            self._render_filmstrip()
            self.lbl_speak_status.setText(
                "✓ تمّ تحديث الصورة من الإنترنت بنجاح!" if self.lang == "ar" else "✓ Passendes Foto aus dem Internet geladen & lokal gespeichert!"
            )
        else:
            self.lbl_speak_status.setText(
                "تعذّر تحميل الصورة (تحقّق من الاتصال بالإنترنت)."
                if self.lang == "ar"
                else "Bild-Download nicht möglich (Internetverbindung prüfen)."
            )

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
        img.clicked.connect(self.play_active_word)
        lay.addWidget(img, 1)
        cap = QLabel(f"{c['ar']}   —   {c.get('de', '') if self.lang == 'de' else c.get('hint_ar', '')}\n{c.get('statement_ar', '')}")
        cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cap.setFont(QFont("Amiri", 22, QFont.Weight.Bold))
        lay.addWidget(cap)
        dlg.exec()

    # ------------------------------------------------------------------ Rendering
    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def _render_vowel_strip(self, card: dict[str, Any]) -> None:
        self._clear_layout(self.vowel_strip_lay)
        lv = card.get("letter_vowels") or {}
        short_v = lv.get("short") or []
        long_v = lv.get("long") or []
        if not short_v and not long_v:
            self.vowel_strip.setVisible(False)
            return

        self.vowel_strip.setVisible(True)
        is_ar = self.lang == "ar"
        is_lang_card = card.get("vowel_type") == "lang"

        # 1. Kurzvokale section
        lbl_s = QLabel("١ · حَرَكَات قَصِيرَة:" if is_ar else "1 · Kurzvokale:")
        lbl_s.setProperty("class", "badgeTeal" if not is_lang_card else "badgeNeutral")
        self.vowel_strip_lay.addWidget(lbl_s)
        for v in short_v:
            btn = QPushButton(v["ar"])
            btn.setProperty("class", "pillBtn")
            btn.setFont(QFont("Amiri", 14, QFont.Weight.Bold))
            btn.setToolTip(f"{v.get('name_de', '')} ({v.get('latin', '')}) — klicken zum Hören")
            txt = v["ar"]
            btn.clicked.connect(lambda _=False, t=txt: self.audio.play_arabic(t))
            self.vowel_strip_lay.addWidget(btn)

        arr = QLabel("←" if is_ar else "→")
        arr.setStyleSheet("font-weight: 800; font-size: 14px; color: #94A3B8; padding: 0 4px;")
        self.vowel_strip_lay.addWidget(arr)

        # 2. Langvokale section
        lbl_l = QLabel("٢ · مُدُود طَوِيلَة:" if is_ar else "2 · Langvokale:")
        lbl_l.setProperty("class", "badgeIndigo" if is_lang_card else "badgeNeutral")
        self.vowel_strip_lay.addWidget(lbl_l)
        for v in long_v:
            btn = QPushButton(v["ar"])
            btn.setProperty("class", "pillBtn")
            btn.setFont(QFont("Amiri", 14, QFont.Weight.Bold))
            btn.setToolTip(f"{v.get('name_de', '')} ({v.get('latin', '')}) — klicken zum Hören")
            txt = v["ar"]
            btn.clicked.connect(lambda _=False, t=txt: self.audio.play_arabic(t))
            self.vowel_strip_lay.addWidget(btn)

        self.vowel_strip_lay.addStretch(1)

        # Sequence indicator: e.g. "2 Kurzvokal-Bilder → 1 Langvokal-Bild"
        k_cnt = sum(1 for x in self.cards if x.get("vowel_type") == "kurz")
        l_cnt = sum(1 for x in self.cards if x.get("vowel_type") == "lang")
        seq_lbl = QLabel(
            f"التَّرْتِيب: {k_cnt} قَصِير ← {l_cnt} طَوِيل"
            if is_ar
            else f"Reihenfolge: {k_cnt} Kurzvokal → {l_cnt} Langvokal"
        )
        seq_lbl.setProperty("class", "muted")
        self.vowel_strip_lay.addWidget(seq_lbl)

    def _render_card(self) -> None:
        c = self.current_card()
        is_ar = self.lang == "ar"
        if not c:
            self.lbl_summary.setText("0 Karten")
            self.vowel_strip.setVisible(False)
            return

        total = len(self.cards)
        self.lbl_summary.setText(
            f"{total} بطاقة · حركات قصيرة أولاً ثمّ مدود طويلة (انقر على الصورة للصوت)"
            if is_ar
            else f"{total} Großbild-Karten · Zuerst Kurzvokale, dann Langvokale · Klick auf Bild = Sound"
        )
        self._render_vowel_strip(c)

        self.hero_img.set_media(c["image_url"])
        self.lbl_pos_badge.setText(c.get("position_label_ar" if is_ar else "position_label_de", ""))

        is_lang = c.get("vowel_type") == "lang"
        self.lbl_vowel_badge.setText(
            ("٢ · مَدّ طَوِيل" if is_ar else "2 · LANGVOKAL")
            if is_lang
            else ("١ · حَرَكَة قَصِيرَة" if is_ar else "1 · KURZVOKAL")
        )
        self.lbl_vowel_badge.setProperty("class", "badgeIndigo" if is_lang else "badgeTeal")
        self.lbl_vowel_badge.style().unpolish(self.lbl_vowel_badge)
        self.lbl_vowel_badge.style().polish(self.lbl_vowel_badge)

        lname = c.get("letter_name_ar" if is_ar else "letter_name_de", "")
        self.btn_letter_medallion.setText(f"🗣️ {c.get('target_letter', 'ا')} · {lname}")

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
        self._update_filmstrip_active()

    def _render_filmstrip(self) -> None:
        self._clear_layout(self.film_layout)
        self._film_cards.clear()
        is_ar = self.lang == "ar"
        for idx, c in enumerate(self.cards[:40]):
            box = QFrame()
            box.setProperty("class", "filmCard")
            box.setProperty("active", "true" if idx == self.index else "false")
            box.setFixedSize(128, 112)
            bl = QVBoxLayout(box)
            bl.setContentsMargins(6, 5, 6, 4)
            bl.setSpacing(2)

            v_badge = QLabel("مدّ طويل" if (is_ar and c.get("vowel_type") == "lang") else ("قصير" if is_ar else ("LANG" if c.get("vowel_type") == "lang" else "KURZ")))
            v_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            v_badge.setStyleSheet(
                f"font-size: 9px; font-weight: 800; color: {'#4F46E5' if c.get('vowel_type') == 'lang' else '#0D9488'}; background: transparent;"
            )
            thumb = MediaImageWidget(radius=8)
            thumb.setFixedSize(114, 58)
            thumb.set_media(c["image_url"])
            thumb.clicked.connect(lambda i=idx: self._jump_idx(i))
            cap = QLabel(f"{c['ar']} · {c.get('position_label_ar' if is_ar else 'de', '').split('/')[0].strip()}")
            cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cap.setStyleSheet("font-size: 11px; font-weight: 600; background: transparent;")
            bl.addWidget(v_badge)
            bl.addWidget(thumb)
            bl.addWidget(cap)
            self.film_layout.addWidget(box)
            self._film_cards.append(box)
        self.film_layout.addStretch()

    def _update_filmstrip_active(self) -> None:
        for idx, box in enumerate(self._film_cards):
            want = "true" if idx == self.index else "false"
            if box.property("active") != want:
                box.setProperty("active", want)
                box.style().unpolish(box)
                box.style().polish(box)

    def _jump_idx(self, idx: int) -> None:
        self.index = idx
        self._render_card()
        if self.auto_sound:
            QTimer.singleShot(90, self.play_active_word)
