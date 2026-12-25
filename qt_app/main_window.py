"""Main Window for Bayan (بيان) — Offline-First Native Python Qt6 Desktop Application."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.models import CarouselFilterRequest
from app.template_store import TemplateStore
from qt_app.audio_engine import OfflineAudioEngine
from qt_app.i18n import tr
from qt_app.theme import QSS_THEME
from qt_app.views.articulation_view import ArticulationView
from qt_app.views.carousel_view import CarouselView
from qt_app.views.level2_view import Level2View
from qt_app.views.pairs_view import PairsView
from qt_app.views.quiz_view import QuizView
from qt_app.views.studio_view import StudioView


class BayanMainWindow(QMainWindow):
    """Primary desktop window hosting all 6 Arabic learning modules (Stufe 1 & 2) completely offline by default."""

    def __init__(self, initial_lang: str = "de", enable_network: bool = False) -> None:
        super().__init__()
        self.lang = initial_lang
        self.network_enabled = enable_network

        self.store = TemplateStore()
        self.audio = OfflineAudioEngine(self)
        self.audio.network_enabled = enable_network

        self.setMinimumSize(1180, 740)
        self.resize(1340, 840)
        self.setStyleSheet(QSS_THEME)

        central = QWidget()
        central.setObjectName("CentralRoot")
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Top Bar
        top_bar = QFrame()
        top_bar.setObjectName("TopBar")
        top_lay = QHBoxLayout(top_bar)
        top_lay.setContentsMargins(14, 10, 14, 10)
        top_lay.setSpacing(10)

        # Brand
        brand_row = QHBoxLayout()
        brand_row.setSpacing(8)
        self.lbl_glyph = QLabel("بَيَان")
        self.lbl_glyph.setObjectName("BrandGlyph")
        b_meta = QVBoxLayout()
        b_meta.setSpacing(1)
        self.lbl_brand_title = QLabel()
        self.lbl_brand_title.setObjectName("BrandTitle")
        self.lbl_brand_sub = QLabel()
        self.lbl_brand_sub.setObjectName("BrandSub")
        b_meta.addWidget(self.lbl_brand_title)
        b_meta.addWidget(self.lbl_brand_sub)
        brand_row.addWidget(self.lbl_glyph)
        brand_row.addLayout(b_meta)
        top_lay.addLayout(brand_row)

        # Pill Navigation (6 Modules: 5x Stufe 1 + Stufe 2 100 Geschichten)
        nav_bar = QFrame()
        nav_bar.setObjectName("NavPillBar")
        nav_lay = QHBoxLayout(nav_bar)
        nav_lay.setContentsMargins(3, 3, 3, 3)
        nav_lay.setSpacing(3)
        self.nav_buttons: list[QPushButton] = []
        for idx in range(6):
            btn = QPushButton()
            btn.setProperty("class", "navTab")
            btn.clicked.connect(lambda _=False, i=idx: self.switch_tab(i))
            nav_lay.addWidget(btn)
            self.nav_buttons.append(btn)
        top_lay.addWidget(nav_bar, 1)

        # Right Controls: Mastery Pill, Slow Mode, Optional Network Toggle, DE / عربي Switch
        self.lbl_progress = QLabel("0/28 · 0/100 ✓")
        self.lbl_progress.setProperty("class", "badgeTeal")

        self.chk_slow = QCheckBox()
        self.chk_slow.toggled.connect(self._on_slow_toggled)

        self.btn_network = QPushButton()
        self.btn_network.setProperty("class", "secondaryBtn")
        self.btn_network.setCheckable(True)
        self.btn_network.setChecked(self.network_enabled)
        self.btn_network.toggled.connect(self._on_network_toggled)

        self.btn_lang = QPushButton("عربي")
        self.btn_lang.setProperty("class", "pillBtn")
        self.btn_lang.setProperty("active", "true")
        self.btn_lang.clicked.connect(self._toggle_language)

        top_lay.addWidget(self.lbl_progress)
        top_lay.addWidget(self.chk_slow)
        top_lay.addWidget(self.btn_network)
        top_lay.addWidget(self.btn_lang)
        outer.addWidget(top_bar)

        # Stacked Views
        self.stack = QStackedWidget()
        self.view_art = ArticulationView(self.store, self.audio)
        self.view_carousel = CarouselView(self.store, self.audio)
        self.view_pairs = PairsView(self.store, self.audio)
        self.view_quiz = QuizView(self.store, self.audio)
        self.view_studio = StudioView(self.store, self.audio)
        self.view_level2 = Level2View(self.store, self.audio)

        for v in (
            self.view_art,
            self.view_carousel,
            self.view_pairs,
            self.view_quiz,
            self.view_studio,
            self.view_level2,
        ):
            self.stack.addWidget(v)
        outer.addWidget(self.stack, 1)

        # Status Footer
        self.statusBar().showMessage("Bereit · 100 % Offline-Modus (Stufe 1 + Stufe 2 mit 100 Geschichten)")
        self.audio.status_changed.connect(self.statusBar().showMessage)

        # Cross-view Signals
        self.view_art.open_letter_in_carousel.connect(self._open_letter_in_carousel)
        self.view_art.progress_changed.connect(self._update_progress_pill)
        self.view_carousel.jump_to_articulation.connect(self._jump_to_articulation)
        self.view_carousel.progress_changed.connect(self._update_progress_pill)
        self.view_pairs.launch_carousel.connect(self._launch_custom_carousel)
        self.view_quiz.progress_changed.connect(self._update_progress_pill)
        self.view_studio.template_updated.connect(self._on_template_updated)
        self.view_level2.progress_changed.connect(self._update_progress_pill)

        self._apply_language()
        self._on_network_toggled(self.network_enabled)
        self._update_progress_pill()
        self.switch_tab(0)

    def switch_tab(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _toggle_language(self) -> None:
        self.lang = "ar" if self.lang == "de" else "de"
        self._apply_language()

    def _apply_language(self) -> None:
        is_ar = self.lang == "ar"
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft if is_ar else Qt.LayoutDirection.LeftToRight)
        self.setWindowTitle(tr(self.lang, "windowTitle"))
        self.lbl_brand_title.setText(tr(self.lang, "brandTitle"))
        self.lbl_brand_sub.setText(tr(self.lang, "brandSub"))
        self.chk_slow.setText(tr(self.lang, "slowToggle"))
        self.btn_lang.setText("DE" if is_ar else "عربي")
        self.btn_network.setText(tr(self.lang, "netOn" if self.network_enabled else "netOff"))

        nav_keys = ["navArt", "navCarousel", "navPairs", "navQuiz", "navStudio", "navLevel2"]
        for btn, key in zip(self.nav_buttons, nav_keys):
            btn.setText(tr(self.lang, key))

        for v in (
            self.view_art,
            self.view_carousel,
            self.view_pairs,
            self.view_quiz,
            self.view_studio,
            self.view_level2,
        ):
            v.set_language(self.lang)

    def _on_slow_toggled(self, checked: bool) -> None:
        self.audio.slow_mode = checked

    def _on_network_toggled(self, checked: bool) -> None:
        self.network_enabled = checked
        self.audio.network_enabled = checked
        self.btn_network.setText(tr(self.lang, "netOn" if checked else "netOff"))
        self.btn_network.setProperty("class", "tealBtn" if checked else "secondaryBtn")
        self.btn_network.style().unpolish(self.btn_network)
        self.btn_network.style().polish(self.btn_network)
        self.view_studio.set_network_enabled(checked)
        self.statusBar().showMessage(
            "Netzwerk-Option aktiviert (URL-Downloads & Web-Server verfügbar)"
            if checked
            else "Offline-Modus aktiv — kein Netzwerk erforderlich"
        )

    def _update_progress_pill(self) -> None:
        prog = self.store.get_progress()
        m = len(prog.get("mastered_letters", []))
        s = len(prog.get("completed_stories", []))
        self.lbl_progress.setText(f"{m}/28 · {s}/100 ✓")

    def _open_letter_in_carousel(self, letter_id: str, word_id: str) -> None:
        self.view_carousel.load_deck(CarouselFilterRequest(letter_ids=[letter_id]), jump_word_id=word_id)
        self.switch_tab(1)

    def _jump_to_articulation(self, letter_id: str) -> None:
        self.view_art.select_letter(letter_id)
        self.switch_tab(0)

    def _launch_custom_carousel(self, req: CarouselFilterRequest) -> None:
        self.view_carousel.load_deck(req)
        self.switch_tab(1)

    def _on_template_updated(self) -> None:
        self.view_art.refresh()
        self.view_carousel.load_deck(CarouselFilterRequest())
        self.view_pairs.refresh()
        self.view_quiz.refresh_labels()
        self.view_level2.refresh()
        self._update_progress_pill()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if self.stack.currentIndex() == 1:
            if event.key() == Qt.Key.Key_Right:
                self.view_carousel.step(-1 if self.lang == "ar" else 1)
                return
            if event.key() == Qt.Key.Key_Left:
                self.view_carousel.step(1 if self.lang == "ar" else -1)
                return
            if event.key() == Qt.Key.Key_Space:
                self.view_carousel.play_active_word()
                return
        super().keyPressEvent(event)

    def closeEvent(self, event) -> None:
        self.view_studio._stop_web_server()
        super().closeEvent(event)
