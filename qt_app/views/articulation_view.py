"""View 1: Big 28-Letter Tableau (with Radial Circular Hover Preview 'im Kreis') + Articulation, Vocal-Tract SVG & Handwriting."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont, QMouseEvent
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from qt_app.i18n import highlight_arabic_html, tr
from qt_app.letter_hover_circle import LetterHoverCircleOverlay
from qt_app.trainer_widgets import WritingPad
from qt_app.vocal_tract import build_vocal_tract_svg
from qt_app.widgets import MediaImageWidget


class BigLetterTile(QFrame):
    """Large Figma letter card in the 28-letter Tableau with radial circular hover preview & one-click carousel launch."""

    hovered = Signal(object, dict)  # (tile_widget, letter_data)
    unhovered = Signal()
    clicked_letter = Signal(str)  # Opens Big Image Carousel (Kurz -> Lang + Auto-Sound)
    anatomy_requested = Signal(str)  # Opens Articulation / Vocal-Tract / Handwriting detail

    def __init__(
        self,
        letter_data: dict[str, Any],
        *,
        lang: str = "de",
        active: bool = False,
        mastered: bool = False,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.letter_data = letter_data
        self.letter_id = letter_data["id"]
        self.setProperty("class", "bigLetterTile")
        self.setProperty("active", "true" if active else "false")
        self.setProperty("mastered", "true" if mastered else "false")
        self.setProperty("hovered", "false")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMouseTracking(True)
        self.setMinimumHeight(128)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        is_ar = lang == "ar"
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 5, 8, 6)
        lay.setSpacing(1)

        # Top micro-bar: Order / Mastery badge + quick Anatomy button
        top = QHBoxLayout()
        top.setSpacing(4)
        num_txt = f"#{letter_data['order']:02d}" + (" ✓" if mastered else "")
        lbl_num = QLabel(num_txt)
        lbl_num.setStyleSheet(
            f"font-size: 10px; font-weight: 700; color: {'#0D9488' if mastered else '#94A3B8'}; background: transparent;"
        )
        btn_anat = QPushButton("🗣️")
        btn_anat.setFixedSize(22, 20)
        btn_anat.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_anat.setToolTip(
            "المخرج والرسم التشريحي والكتابة" if is_ar else "Artikulation, Mundraum & Nachzeichnen öffnen"
        )
        btn_anat.setStyleSheet(
            "QPushButton { background: transparent; border: none; border-radius: 6px; padding: 0px; font-size: 11px; }"
            "QPushButton:hover { background: rgba(79,70,229,0.14); }"
        )
        btn_anat.clicked.connect(lambda _=False, lid=self.letter_id: self.anatomy_requested.emit(lid))

        top.addWidget(lbl_num)
        top.addStretch(1)
        top.addWidget(btn_anat)
        lay.addLayout(top)

        # Huge Arabic Glyph
        lbl_glyph = QLabel(letter_data["letter"])
        lbl_glyph.setFont(QFont("Amiri", 38, QFont.Weight.Bold))
        lbl_glyph.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_glyph.setStyleSheet("background: transparent;")
        lbl_glyph.setMinimumHeight(64)  # room for descenders such as in ج and ص
        lay.addWidget(lbl_glyph)

        # Letter name
        name = letter_data["name_ar"] if is_ar else letter_data["name_de"].replace(" (emph.)", "").replace(" (tief)", "").replace(" (weich)", "")
        lbl_name = QLabel(name)
        lbl_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_name.setStyleSheet("font-size: 12px; font-weight: 700; background: transparent;")
        lay.addWidget(lbl_name)

        # Subtle mini forms preview (Initial · Medial · Final)
        f = letter_data.get("forms") or {}
        forms_line = f"{f.get('initial', '')}  ·  {f.get('medial', '')}  ·  {f.get('final', '')}"
        lbl_forms = QLabel(forms_line)
        lbl_forms.setFont(QFont("Amiri", 11))
        lbl_forms.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_forms.setProperty("class", "muted")
        lbl_forms.setStyleSheet("background: transparent;")
        lay.addWidget(lbl_forms)

    def enterEvent(self, event) -> None:  # noqa: N802
        self.setProperty("hovered", "true")
        self.style().unpolish(self)
        self.style().polish(self)
        self.hovered.emit(self, self.letter_data)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self.setProperty("hovered", "false")
        self.style().unpolish(self)
        self.style().polish(self)
        self.unhovered.emit()
        super().leaveEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked_letter.emit(self.letter_id)
            event.accept()
            return
        super().mousePressEvent(event)


class ArticulationView(QScrollArea):
    """Module 1: Big 28-Letter Tableau (with Radial Circular Hover Preview) + Articulation, Vowels & Handwriting."""

    open_letter_in_carousel = Signal(str, str)  # (letter_id, optional_word_id)
    progress_changed = Signal()

    def __init__(self, store, audio, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"
        self.zone_filter = "all"
        self.active_letter_id = "alif"
        self._dark_mode = False
        self._mode_index = 0  # 0 = Big Letter Tableau (Default!), 1 = Articulation & Handwriting

        # Floating Radial Circular Hover Overlay ('im Kreis')
        self.hover_circle = LetterHoverCircleOverlay()
        self._hide_hover_timer = QTimer(self)
        self._hide_hover_timer.setSingleShot(True)
        self._hide_hover_timer.setInterval(95)
        self._hide_hover_timer.timeout.connect(self.hover_circle.hide)
        self._tableau_tiles: dict[str, BigLetterTile] = {}

        self.setWidgetResizable(True)
        root = QWidget()
        self.setWidget(root)
        self.main_layout = QVBoxLayout(root)
        self.main_layout.setContentsMargins(18, 14, 18, 22)
        self.main_layout.setSpacing(12)

        # ==================== TOP HEADER + MODE SWITCHER ====================
        hdr_row = QHBoxLayout()
        hdr_row.setSpacing(12)

        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        self.lbl_title = QLabel()
        self.lbl_title.setProperty("class", "h1")
        self.lbl_sub = QLabel()
        self.lbl_sub.setProperty("class", "muted")
        self.lbl_sub.setWordWrap(True)
        title_box.addWidget(self.lbl_title)
        title_box.addWidget(self.lbl_sub)
        hdr_row.addLayout(title_box, 1)

        mode_box = QFrame()
        mode_box.setObjectName("NavPillBar")
        ml = QHBoxLayout(mode_box)
        ml.setContentsMargins(4, 4, 4, 4)
        ml.setSpacing(4)
        self.btn_mode_tableau = QPushButton("🔤 Großes Buchstaben-Tablo")
        self.btn_mode_tableau.setProperty("class", "navTab")
        self.btn_mode_tableau.clicked.connect(lambda: self.set_mode(0))

        self.btn_mode_anatomy = QPushButton("🗣️ Artikulation && Schreiben")
        self.btn_mode_anatomy.setProperty("class", "navTab")
        self.btn_mode_anatomy.clicked.connect(lambda: self.set_mode(1))

        ml.addWidget(self.btn_mode_tableau)
        ml.addWidget(self.btn_mode_anatomy)
        hdr_row.addWidget(mode_box)
        self.main_layout.addLayout(hdr_row)

        # Zone Filter Bar
        self.zone_bar = QHBoxLayout()
        self.zone_bar.setSpacing(6)
        self.main_layout.addLayout(self.zone_bar)

        # ==================== STACKED MODE CONTENT ====================
        self.mode_stack = QStackedWidget()
        self.main_layout.addWidget(self.mode_stack, 1)

        # ---------- PAGE 0: GROSSES BUCHSTABEN-TABLO (7x4 BIG TILES) ----------
        page_tab = QWidget()
        pt_lay = QVBoxLayout(page_tab)
        pt_lay.setContentsMargins(0, 0, 0, 0)
        pt_lay.setSpacing(10)

        # Crisp Figma Instruction Banner
        hint_bar = QFrame()
        hint_bar.setProperty("class", "editBox")
        hbl = QHBoxLayout(hint_bar)
        hbl.setContentsMargins(14, 9, 14, 9)
        hbl.setSpacing(10)
        self.lbl_tableau_hint = QLabel()
        self.lbl_tableau_hint.setWordWrap(True)
        self.lbl_tableau_hint.setStyleSheet("font-size: 13px; font-weight: 600; background: transparent;")
        hbl.addWidget(self.lbl_tableau_hint, 1)
        pt_lay.addWidget(hint_bar)

        self.tableau_widget = QWidget()
        self.tableau_grid = QGridLayout(self.tableau_widget)
        self.tableau_grid.setContentsMargins(0, 0, 0, 0)
        self.tableau_grid.setSpacing(9)
        pt_lay.addWidget(self.tableau_widget)
        pt_lay.addStretch(1)
        self.mode_stack.addWidget(page_tab)

        # ---------- PAGE 1: ARTIKULATION, MUNDRAUM & SCHREIBEN ----------
        page_anat = QWidget()
        pa_lay = QVBoxLayout(page_anat)
        pa_lay.setContentsMargins(0, 0, 0, 0)
        pa_lay.setSpacing(12)

        # Compact 28-Letter Selector Strip (2 rows x 14 columns)
        self.letter_grid_widget = QWidget()
        self.letter_grid = QGridLayout(self.letter_grid_widget)
        self.letter_grid.setContentsMargins(0, 0, 0, 0)
        self.letter_grid.setSpacing(6)
        pa_lay.addWidget(self.letter_grid_widget)

        # Two-column stage: Left (Anatomy + Writing Pad), Right (Forms + Vowels + Positional Words)
        stage = QHBoxLayout()
        stage.setSpacing(16)
        pa_lay.addLayout(stage, 1)

        # LEFT COLUMN
        left_col = QVBoxLayout()
        left_col.setSpacing(14)
        stage.addLayout(left_col, 10)

        # Anatomy & Phonetic Card
        self.anat_card = QFrame()
        self.anat_card.setProperty("class", "card")
        anat_lay = QVBoxLayout(self.anat_card)
        anat_lay.setContentsMargins(18, 16, 18, 16)
        anat_lay.setSpacing(12)

        hero_row = QHBoxLayout()
        self.lbl_hero_glyph = QLabel("ا")
        self.lbl_hero_glyph.setProperty("class", "arabicHero")
        self.lbl_hero_glyph.setFixedSize(74, 74)
        self.lbl_hero_glyph.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero_row.addWidget(self.lbl_hero_glyph)

        meta_box = QVBoxLayout()
        meta_box.setSpacing(2)
        self.lbl_letter_name = QLabel()
        self.lbl_letter_name.setProperty("class", "h2")
        self.lbl_letter_meta = QLabel()
        self.lbl_letter_meta.setProperty("class", "muted")
        meta_box.addWidget(self.lbl_letter_name)
        meta_box.addWidget(self.lbl_letter_meta)
        hero_row.addLayout(meta_box, 1)
        anat_lay.addLayout(hero_row)

        # Audio / Mastery / Carousel buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        self.btn_play_letter = QPushButton()
        self.btn_play_letter.setProperty("class", "primaryBtn")
        self.btn_play_letter.clicked.connect(self._play_current_letter)

        self.btn_master = QPushButton()
        self.btn_master.setProperty("class", "secondaryBtn")
        self.btn_master.clicked.connect(self._toggle_master_letter)

        self.btn_open_carousel = QPushButton()
        self.btn_open_carousel.setProperty("class", "indigoBtn")
        self.btn_open_carousel.clicked.connect(lambda: self.open_letter_in_carousel.emit(self.active_letter_id, ""))

        btn_row.addWidget(self.btn_play_letter)
        btn_row.addWidget(self.btn_master)
        btn_row.addWidget(self.btn_open_carousel)
        btn_row.addStretch()
        anat_lay.addLayout(btn_row)

        # Vocal-tract SVG box
        svg_frame = QFrame()
        svg_frame.setProperty("class", "softBox")
        svg_lay = QVBoxLayout(svg_frame)
        svg_lay.setContentsMargins(10, 10, 10, 10)
        self.svg_widget = MediaImageWidget(radius=12)
        self.svg_widget.setMinimumHeight(235)
        self.svg_widget.setMaximumHeight(265)
        svg_lay.addWidget(self.svg_widget)

        self.lbl_makhraj_kicker = QLabel()
        self.lbl_makhraj_kicker.setProperty("class", "badgeCedar")
        self.lbl_makhraj_point = QLabel()
        self.lbl_makhraj_point.setWordWrap(True)
        self.lbl_makhraj_point.setStyleSheet("font-weight: 700; margin-top: 4px;")
        svg_lay.addWidget(self.lbl_makhraj_kicker, alignment=Qt.AlignmentFlag.AlignLeft)
        svg_lay.addWidget(self.lbl_makhraj_point)
        anat_lay.addWidget(svg_frame)

        # Coaching explanations
        self.lbl_howto_title = QLabel()
        self.lbl_howto_title.setProperty("class", "h3")
        self.lbl_howto = QLabel()
        self.lbl_howto.setWordWrap(True)
        self.lbl_howto.setProperty("class", "muted")
        anat_lay.addWidget(self.lbl_howto_title)
        anat_lay.addWidget(self.lbl_howto)

        hint_frame = QFrame()
        hint_frame.setProperty("class", "hintBox")
        hint_lay = QVBoxLayout(hint_frame)
        hint_lay.setContentsMargins(12, 10, 12, 10)
        self.lbl_tip_title = QLabel()
        self.lbl_tip_title.setStyleSheet("font-weight: 700; color: #0F766E;")
        self.lbl_tip = QLabel()
        self.lbl_tip.setWordWrap(True)
        self.lbl_tip.setStyleSheet("color: #115E59;")
        hint_lay.addWidget(self.lbl_tip_title)
        hint_lay.addWidget(self.lbl_tip)
        anat_lay.addWidget(hint_frame)

        self.badges_row = QHBoxLayout()
        self.badges_row.setSpacing(6)
        anat_lay.addLayout(self.badges_row)
        left_col.addWidget(self.anat_card)

        # Interactive Handwriting Pad Card
        write_card = QFrame()
        write_card.setProperty("class", "card")
        write_lay = QVBoxLayout(write_card)
        write_lay.setContentsMargins(16, 14, 16, 14)
        w_head = QHBoxLayout()
        self.lbl_write_title = QLabel()
        self.lbl_write_title.setProperty("class", "h3")
        self.btn_clear_canvas = QPushButton()
        self.btn_clear_canvas.setProperty("class", "secondaryBtn")
        self.trace_canvas = WritingPad()
        self.btn_clear_canvas.clicked.connect(self.trace_canvas.clear_canvas)
        w_head.addWidget(self.lbl_write_title)
        w_head.addStretch()
        self.btn_demo_canvas = QPushButton("▶")
        self.btn_demo_canvas.setProperty("class", "secondaryBtn")
        self.btn_demo_canvas.clicked.connect(self.trace_canvas.demonstrate)
        self.btn_check_canvas = QPushButton("✓")
        self.btn_check_canvas.setProperty("class", "primaryBtn")
        self.btn_check_canvas.clicked.connect(
            lambda: self.lbl_write_result.setText(self.trace_canvas.verdict(self.lang))
        )
        self.trace_canvas.changed.connect(lambda: self.lbl_write_result.setText(""))
        w_head.addWidget(self.btn_demo_canvas)
        w_head.addWidget(self.btn_check_canvas)
        w_head.addWidget(self.btn_clear_canvas)
        write_lay.addLayout(w_head)
        write_lay.addWidget(self.trace_canvas)
        self.lbl_write_result = QLabel()
        self.lbl_write_result.setProperty("class", "h3")
        write_lay.addWidget(self.lbl_write_result)
        left_col.addWidget(write_card)
        left_col.addStretch()

        # RIGHT COLUMN
        right_col = QVBoxLayout()
        right_col.setSpacing(14)
        stage.addLayout(right_col, 11)

        # 4 Letter Forms Card
        forms_card = QFrame()
        forms_card.setProperty("class", "card")
        forms_lay = QVBoxLayout(forms_card)
        forms_lay.setContentsMargins(16, 14, 16, 14)
        f_head = QHBoxLayout()
        self.lbl_forms_title = QLabel()
        self.lbl_forms_title.setProperty("class", "h3")
        self.lbl_sun_moon = QLabel()
        self.lbl_sun_moon.setProperty("class", "badgeCedar")
        f_head.addWidget(self.lbl_forms_title)
        f_head.addStretch()
        f_head.addWidget(self.lbl_sun_moon)
        forms_lay.addLayout(f_head)

        self.lbl_connect_note = QLabel()
        self.lbl_connect_note.setProperty("class", "muted")
        forms_lay.addWidget(self.lbl_connect_note)

        self.forms_row = QHBoxLayout()
        self.forms_row.setSpacing(8)
        forms_lay.addLayout(self.forms_row)
        right_col.addWidget(forms_card)

        # Short & Long Vowels Card
        vowels_card = QFrame()
        vowels_card.setProperty("class", "card")
        vowels_lay = QVBoxLayout(vowels_card)
        vowels_lay.setContentsMargins(16, 14, 16, 14)
        v_head = QHBoxLayout()
        self.lbl_vowels_title = QLabel()
        self.lbl_vowels_title.setProperty("class", "h3")
        self.btn_play_all_vowels = QPushButton()
        self.btn_play_all_vowels.setProperty("class", "secondaryBtn")
        self.btn_play_all_vowels.clicked.connect(self._play_all_vowels)
        v_head.addWidget(self.lbl_vowels_title)
        v_head.addStretch()
        v_head.addWidget(self.btn_play_all_vowels)
        vowels_lay.addLayout(v_head)

        self.lbl_short_v = QLabel()
        self.lbl_short_v.setProperty("class", "muted")
        vowels_lay.addWidget(self.lbl_short_v)
        self.short_vowels_row = QHBoxLayout()
        self.short_vowels_row.setSpacing(8)
        vowels_lay.addLayout(self.short_vowels_row)

        self.lbl_long_v = QLabel()
        self.lbl_long_v.setProperty("class", "muted")
        vowels_lay.addWidget(self.lbl_long_v)
        self.long_vowels_row = QHBoxLayout()
        self.long_vowels_row.setSpacing(8)
        vowels_lay.addLayout(self.long_vowels_row)
        right_col.addWidget(vowels_card)

        # Positional Words Card (Anfang / Mitte / Ende)
        words_card = QFrame()
        words_card.setProperty("class", "card")
        words_lay = QVBoxLayout(words_card)
        words_lay.setContentsMargins(16, 14, 16, 14)
        self.lbl_pos_words = QLabel()
        self.lbl_pos_words.setProperty("class", "h3")
        words_lay.addWidget(self.lbl_pos_words)

        self.pos_words_row = QHBoxLayout()
        self.pos_words_row.setSpacing(10)
        words_lay.addLayout(self.pos_words_row)
        right_col.addWidget(words_card)
        right_col.addStretch()

        self.mode_stack.addWidget(page_anat)

        self.set_mode(0)
        self.refresh()

    # ------------------------------------------------------------------ Helpers & Lifecycle
    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w:
                w.hide()
                w.setParent(None)
                w.deleteLater()

    def set_dark_mode(self, dark: bool) -> None:
        self._dark_mode = dark
        self.hover_circle.set_dark_mode(dark)

    def set_mode(self, index: int) -> None:
        self._mode_index = 0 if index == 0 else 1
        self.hover_circle.hide()
        self.mode_stack.setCurrentIndex(self._mode_index)
        for i, btn in enumerate((self.btn_mode_tableau, self.btn_mode_anatomy)):
            btn.setProperty("active", "true" if i == self._mode_index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def hideEvent(self, event) -> None:  # noqa: N802
        self.hover_circle.hide()
        super().hideEvent(event)

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.hover_circle.set_language(lang)
        self.refresh()

    def select_letter(self, letter_id: str, *, show_anatomy: bool = False) -> None:
        self.zone_filter = "all"
        self.active_letter_id = letter_id
        self.set_mode(1 if show_anatomy else 0)
        self.refresh()

    def _get_letters(self) -> list[dict[str, Any]]:
        letters = self.store.get_template().get("letters", [])
        if self.zone_filter == "all":
            return letters
        return [l for l in letters if l["zone"] == self.zone_filter]

    def _current_letter(self) -> dict[str, Any]:
        return self.store.find_letter(self.active_letter_id) or self.store.get_template()["letters"][0]

    # ------------------------------------------------------------------ Hover Circle Handlers
    def _on_tile_hovered(self, tile: BigLetterTile, letter_data: dict[str, Any]) -> None:
        self._hide_hover_timer.stop()
        self.hover_circle.show_for_tile(tile, letter_data, lang=self.lang, dark=self._dark_mode)

    def _on_tile_unhovered(self) -> None:
        self._hide_hover_timer.start()

    def _on_tableau_click_letter(self, letter_id: str) -> None:
        self.hover_circle.hide()
        self.active_letter_id = letter_id
        self.open_letter_in_carousel.emit(letter_id, "")

    def _on_tableau_anatomy_letter(self, letter_id: str) -> None:
        self.hover_circle.hide()
        self.active_letter_id = letter_id
        self.set_mode(1)
        self.refresh()
        self._play_current_letter()

    # ------------------------------------------------------------------ Refresh
    def refresh(self) -> None:
        is_ar = self.lang == "ar"
        self.lbl_title.setText(tr(self.lang, "artTitle"))
        self.lbl_sub.setText(tr(self.lang, "artSub"))
        self.btn_mode_tableau.setText("🔤 لَوْحَةُ الحُرُوفِ الكَبِيرَة" if is_ar else "🔤 Großes Buchstaben-Tablo")
        self.btn_mode_anatomy.setText("🗣️ المَخَارِجُ وَالكِتَابَة" if is_ar else "🗣️ Artikulation && Schreiben")
        self.lbl_tableau_hint.setText(
            "💡 مرّر الفأرة فوق أيّ حرف ← تظهر أشكاله (بِدَايَة · وَسَط · نِهَايَة + كلمة) فِي دَائِرَة · انقر على الحرف ← عرض الصُّوَر الكبير (الحركات القصيرة ثمّ المدود الطويلة + صوت تلقائي) · زر 🗣️ لشرح المخرج."
            if is_ar
            else "💡 Maus über Buchstabe → Schreibweise (Anfang · Mitte · Ende + Wort) im Kreis · Klick auf Buchstabe → Großes Bilder-Karussell (zuerst Kurzvokale, dann Langvokale + Auto-Sound) · 🗣️ für Mundraum & Schreiben."
        )
        self.btn_play_letter.setText(tr(self.lang, "listenLetter"))
        self.btn_open_carousel.setText(tr(self.lang, "openCarousel"))
        self.lbl_makhraj_kicker.setText(tr(self.lang, "makhraj"))
        self.lbl_howto_title.setText(tr(self.lang, "howTo"))
        self.lbl_tip_title.setText(tr(self.lang, "tip"))
        self.lbl_write_title.setText(tr(self.lang, "writeTitle"))
        self.btn_clear_canvas.setText(tr(self.lang, "clearCanvas"))
        self.lbl_forms_title.setText(tr(self.lang, "formsTitle"))
        self.lbl_vowels_title.setText(tr(self.lang, "vowelsTitle"))
        self.btn_play_all_vowels.setText(tr(self.lang, "playAllVowels"))
        self.lbl_short_v.setText(tr(self.lang, "shortVowels"))
        self.lbl_long_v.setText(tr(self.lang, "longVowels"))
        self.lbl_pos_words.setText(tr(self.lang, "posWordsTitle"))

        self._render_zone_buttons()
        self._render_big_tableau()
        self._render_letter_grid()
        self._render_detail()

    def _render_zone_buttons(self) -> None:
        self._clear_layout(self.zone_bar)
        is_ar = self.lang == "ar"
        zones = [{"id": "all", "name_de": tr("de", "allZones"), "name_ar": tr("ar", "allZones")}] + self.store.get_template().get("zones", [])
        for z in zones:
            raw_lbl = z["name_ar"] if is_ar else z["name_de"]
            btn = QPushButton(raw_lbl.replace("&", "&&"))
            btn.setProperty("class", "pillBtn")
            btn.setProperty("active", "true" if self.zone_filter == z["id"] else "false")
            zid = z["id"]
            btn.clicked.connect(lambda _=False, z_id=zid: self._set_zone(z_id))
            self.zone_bar.addWidget(btn)
        self.zone_bar.addStretch()

    def _set_zone(self, zid: str) -> None:
        self.hover_circle.hide()
        self.zone_filter = zid
        filtered = self._get_letters()
        if filtered and not any(l["id"] == self.active_letter_id for l in filtered):
            self.active_letter_id = filtered[0]["id"]
        self.refresh()

    def _render_big_tableau(self) -> None:
        self._clear_layout(self.tableau_grid)
        self._tableau_tiles.clear()
        letters = self._get_letters()
        mastered = set(self.store.get_progress().get("mastered_letters", []))
        cols = 7
        for idx, l in enumerate(letters):
            row = idx // cols
            # RTL Arabic alphabet order: Alif top-right! (When app is RTL, Qt flips columns automatically)
            col = (idx % cols) if self.lang == "ar" else (cols - 1) - (idx % cols)
            tile = BigLetterTile(
                l,
                lang=self.lang,
                active=(l["id"] == self.active_letter_id),
                mastered=(l["id"] in mastered),
            )
            tile.hovered.connect(self._on_tile_hovered)
            tile.unhovered.connect(self._on_tile_unhovered)
            tile.clicked_letter.connect(self._on_tableau_click_letter)
            tile.anatomy_requested.connect(self._on_tableau_anatomy_letter)
            self.tableau_grid.addWidget(tile, row, col)
            self._tableau_tiles[l["id"]] = tile
        for c in range(cols):
            self.tableau_grid.setColumnStretch(c, 1)

    def _render_letter_grid(self) -> None:
        self._clear_layout(self.letter_grid)
        is_ar = self.lang == "ar"
        letters = self._get_letters()
        mastered = set(self.store.get_progress().get("mastered_letters", []))
        cols = 14
        for idx, l in enumerate(letters):
            row = idx // cols
            col = (idx % cols) if is_ar else (cols - 1) - (idx % cols)
            name = l["name_ar"] if is_ar else l["name_de"].replace(" (emph.)", "").replace(" (tief)", "").replace(" (weich)", "")
            mark = " ✓" if l["id"] in mastered else ""
            btn = QPushButton(f"{l['letter']}\n{name}{mark}")
            btn.setProperty("class", "letterChip")
            btn.setProperty("active", "true" if l["id"] == self.active_letter_id else "false")
            btn.setProperty("mastered", "true" if l["id"] in mastered else "false")
            btn.setMinimumSize(46, 52)
            btn.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            btn.setFont(QFont("Amiri", 12))
            lid = l["id"]
            btn.clicked.connect(lambda _=False, letter_id=lid: self._on_pick_letter(letter_id))
            self.letter_grid.addWidget(btn, row, col)

    def _on_pick_letter(self, letter_id: str) -> None:
        self.active_letter_id = letter_id
        self.refresh()
        self._play_current_letter()

    def _play_current_letter(self) -> None:
        l = self._current_letter()
        self.audio.play_arabic(l["name_ar"])

    def _toggle_master_letter(self) -> None:
        prog = self.store.get_progress()
        m_letters = set(prog.get("mastered_letters", []))
        if self.active_letter_id in m_letters:
            m_letters.remove(self.active_letter_id)
        else:
            m_letters.add(self.active_letter_id)
        from app.models import ProgressUpdateRequest

        self.store.save_progress(
            ProgressUpdateRequest(
                mastered_letters=sorted(m_letters),
                mastered_words=prog.get("mastered_words", []),
                quiz_correct=prog.get("quiz_correct", 0),
                quiz_total=prog.get("quiz_total", 0),
            )
        )
        self.refresh()
        self.progress_changed.emit()

    def _render_detail(self) -> None:
        l = self._current_letter()
        is_ar = self.lang == "ar"
        mastered = set(self.store.get_progress().get("mastered_letters", []))
        is_m = l["id"] in mastered

        self.lbl_hero_glyph.setText(l["letter"])
        self.lbl_letter_name.setText(f"حَرْفُ {l['name_ar']}" if is_ar else f"{l['name_de']} ({l['name_ar']})")
        self.lbl_letter_meta.setText(l["group_ar"] if is_ar else f"{l['ipa']}  ·  {l['group_de']}")

        self.btn_master.setText(tr(self.lang, "masterYes" if is_m else "masterNo"))
        self.btn_master.setProperty("class", "tealBtn" if is_m else "secondaryBtn")
        self.btn_master.style().unpolish(self.btn_master)
        self.btn_master.style().polish(self.btn_master)

        # Vocal-tract SVG rendered crisply via QSvgRenderer
        self.svg_widget.set_svg_bytes(build_vocal_tract_svg(l["zone"], l["letter"], self.lang))
        art = l["articulation"]
        self.lbl_makhraj_point.setText(art["point_ar"] if is_ar else f"{art['point_de']} ({art['point_ar']})")
        self.lbl_howto.setText(art["how_to_ar"] if is_ar else art["how_to_de"])
        self.lbl_tip.setText(art["tip_ar"] if is_ar else art["tip_de"])

        self._clear_layout(self.badges_row)
        for text in (
            art["voicing_ar"] if is_ar else art["voicing_de"],
            art["airflow_ar"] if is_ar else art["airflow_de"],
            l["sun_moon_ar"] if is_ar else l["sun_moon_de"],
        ):
            b = QLabel(text)
            b.setProperty("class", "badgeNeutral")
            self.badges_row.addWidget(b)
        self.badges_row.addStretch()

        self.trace_canvas.set_letter(l["letter"])

        # 4 Forms (displayed RTL: Einzeln on right -> Am Ende on left)
        self.lbl_sun_moon.setText(l["sun_moon_ar"] if is_ar else l["sun_moon_de"])
        self.lbl_connect_note.setText(
            ("يتّصل بما قبله وبما بعده." if is_ar else "Verbindet nach rechts und nach links.")
            if l["connects_left"]
            else ("يتّصل بما قبله فقط ولا يتّصل بما بعده!" if is_ar else "Verbindet nur nach rechts – nach links bleibt eine Lücke!")
        )
        self._clear_layout(self.forms_row)
        forms_spec = [
            ("final", "Am Ende", "نِهَايَة"),
            ("medial", "In der Mitte", "وَسَط"),
            ("initial", "Am Anfang", "بِدَايَة"),
            ("isolated", "Einzeln", "مُنْفَصِل"),
        ]
        for key, lbl_de, lbl_ar in forms_spec:
            tile = QFrame()
            tile.setProperty("class", "softBox")
            tl = QVBoxLayout(tile)
            tl.setContentsMargins(8, 8, 8, 8)
            tl.setSpacing(2)
            g = QLabel(l["forms"][key])
            g.setAlignment(Qt.AlignmentFlag.AlignCenter)
            g.setFont(QFont("Amiri", 26, QFont.Weight.Bold))
            t_lbl = QLabel(lbl_ar if is_ar else f"{lbl_de}\n{lbl_ar}")
            t_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            t_lbl.setProperty("class", "muted")
            tl.addWidget(g)
            tl.addWidget(t_lbl)
            self.forms_row.addWidget(tile)

        # Short & Long Vowels
        self._render_vowels(l["vowels"]["short"], self.short_vowels_row)
        self._render_vowels(l["vowels"]["long"], self.long_vowels_row)

        # Positional Words (Anfang / Mitte / Ende, ordered Short -> Long)
        self._clear_layout(self.pos_words_row)
        ordered_words = sorted(l.get("words", []), key=lambda x: 0 if x.get("vowel_type") == "kurz" else 1)
        for w in ordered_words[:4]:
            card = QFrame()
            card.setProperty("class", "softBox")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(8, 8, 8, 8)
            cl.setSpacing(5)
            img = MediaImageWidget(radius=10)
            img.setMinimumHeight(105)
            img.setMaximumHeight(120)
            img.set_media(w["image_url"])
            wid = w["id"]
            lid = l["id"]
            img.clicked.connect(lambda l_id=lid, w_id=wid: self.open_letter_in_carousel.emit(l_id, w_id))

            v_tag_txt = ("مدّ طويل" if is_ar else "Langvokal") if w.get("vowel_type") == "lang" else ("قصير" if is_ar else "Kurzvokal")
            pos_tag = QLabel(f"{w['position_label_ar' if is_ar else 'position_label_de']} · {v_tag_txt}")
            pos_tag.setProperty("class", "badgeIndigo" if w.get("vowel_type") == "lang" else "badgeTeal")
            pos_tag.setAlignment(Qt.AlignmentFlag.AlignCenter)

            ar_lbl = QLabel(highlight_arabic_html(w["ar"], l["letter"], True))
            ar_lbl.setTextFormat(Qt.TextFormat.RichText)
            ar_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ar_lbl.setFont(QFont("Amiri", 20, QFont.Weight.Bold))

            sub_lbl = QLabel(w["hint_ar"] if is_ar else f"{w['latin']} · {w['de']}")
            sub_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            sub_lbl.setProperty("class", "muted")

            cl.addWidget(pos_tag)
            cl.addWidget(img)
            cl.addWidget(ar_lbl)
            cl.addWidget(sub_lbl)
            self.pos_words_row.addWidget(card)

    def _render_vowels(self, items: list[dict[str, Any]], layout: QHBoxLayout) -> None:
        self._clear_layout(layout)
        is_ar = self.lang == "ar"
        for v in items:
            bar = "━━━" if v["duration"] == "lang" else ("━" if v["duration"] == "kurz" else "•")
            sub = v["name_ar"] if is_ar else f"{v['latin']}\n{v['name_de']}"
            btn = QPushButton(f"{v['ar']}\n{bar}\n{sub}")
            btn.setProperty("class", "vowelTile")
            btn.setMinimumHeight(88)
            btn.setFont(QFont("Amiri", 14, QFont.Weight.Bold))
            ar_txt = v["ar"]
            btn.clicked.connect(lambda _=False, txt=ar_txt: self.audio.play_arabic(txt))
            layout.addWidget(btn)

    def _play_all_vowels(self) -> None:
        l = self._current_letter()
        seq = [v["ar"] for v in l["vowels"]["short"][:3]] + [v["ar"] for v in l["vowels"]["long"]]
        self.audio.play_sequence(seq)
