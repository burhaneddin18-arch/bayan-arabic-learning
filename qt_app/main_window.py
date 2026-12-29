"""Main Window for Bayan (بيان) v9.0.0 — Figma-Styled Offline-First Python Qt6 Desktop App with Top Menu Bar, Recitation & Auto-Typing Studio, Live Editor & ZIP Updater."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeyEvent, QKeySequence
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.models import CarouselFilterRequest
from app.settings_store import load_settings, save_settings
from app.template_store import TemplateStore
from app.updater import apply_zip_update, build_release_zip, get_version
from qt_app.audio_engine import OfflineAudioEngine
from qt_app.fonts import load_fonts
from qt_app.i18n import tr
from qt_app.recitation_studio import RecitationStudioDialog
from qt_app.settings_dialog import SettingsDialog
from qt_app.theme import get_stylesheet
from qt_app.views.articulation_view import ArticulationView
from qt_app.views.carousel_view import CarouselView
from qt_app.views.level2_view import Level2View
from qt_app.views.levelb_view import LevelBView
from qt_app.views.levelc_view import LevelCView
from qt_app.views.pairs_view import PairsView
from qt_app.views.quiz_view import QuizView
from qt_app.views.quran_stories_view import QuranStoriesView
from qt_app.views.studio_view import StudioView
from qt_app.views.training_view import TrainingView


class BayanMainWindow(QMainWindow):
    """Primary desktop window hosting all 10 Arabic learning modules (Stufe 1, 2, B & C) + Top Menu Bar."""

    def __init__(self, initial_lang: str | None = None, enable_network: bool | None = None) -> None:
        super().__init__()
        load_fonts()
        cfg = load_settings()
        self.theme_name: str = str(cfg.get("theme", "warm"))
        self.lang: str = initial_lang or str(cfg.get("lang", "de"))
        self.network_enabled: bool = (
            bool(cfg.get("network_enabled", False)) if enable_network is None else bool(enable_network)
        )

        self.store = TemplateStore()
        self.audio = OfflineAudioEngine(self)
        self.audio.network_enabled = self.network_enabled

        self.setMinimumSize(1240, 760)
        self.resize(1400, 880)
        self.setStyleSheet(get_stylesheet(self.theme_name))

        # ==================== TOP MENU BAR (Datei, Einstellungen, Ansicht, Hilfe) ====================
        self._build_menu_bar()

        central = QWidget()
        central.setObjectName("CentralRoot")
        self.setCentralWidget(central)
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Top App Header Bar
        top_bar = QFrame()
        top_bar.setObjectName("TopBar")
        top_lay = QHBoxLayout(top_bar)
        top_lay.setContentsMargins(12, 8, 12, 8)
        top_lay.setSpacing(6)

        # Brand
        brand_row = QHBoxLayout()
        brand_row.setSpacing(7)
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

        # Pill Navigation (10 modules)
        nav_bar = QFrame()
        nav_bar.setObjectName("NavPillBar")
        nav_lay = QHBoxLayout(nav_bar)
        nav_lay.setContentsMargins(3, 3, 3, 3)
        nav_lay.setSpacing(2)
        self.nav_buttons: list[QPushButton] = []
        for idx in range(10):
            btn = QPushButton()
            btn.setProperty("class", "navTab")
            btn.clicked.connect(lambda _=False, i=idx: self.switch_tab(i))
            nav_lay.addWidget(btn)
            self.nav_buttons.append(btn)
        top_lay.addWidget(nav_bar, 1)

        # Right Controls: Mastery Pill, Slow Mode, Optional Network Toggle, Settings Gear, DE / عربي Switch
        self.lbl_progress = QLabel("0/28 · 0/100 · 0/30 · 0/68 ✓")
        self.lbl_progress.setProperty("class", "badgeTeal")

        self.chk_slow = QCheckBox()
        self.chk_slow.setToolTip("Langsame Aussprache (0,65×)")
        self.chk_slow.toggled.connect(self._on_slow_toggled)

        self.btn_network = QPushButton()
        self.btn_network.setProperty("class", "secondaryBtn")
        self.btn_network.setCheckable(True)
        self.btn_network.setChecked(self.network_enabled)
        self.btn_network.toggled.connect(self._on_network_toggled)

        self.btn_recitation = QPushButton("🎙")
        self.btn_recitation.setProperty("class", "indigoBtn")
        self.btn_recitation.setToolTip("Rezitations- & Computer-Auto-Tipp-Studio öffnen (Ctrl+R)")
        self.btn_recitation.setFixedSize(34, 32)
        self.btn_recitation.setStyleSheet("padding: 0px;")
        self.btn_recitation.clicked.connect(lambda: self.open_recitation_studio())

        self.btn_settings = QPushButton("⚙")
        self.btn_settings.setProperty("class", "secondaryBtn")
        self.btn_settings.setToolTip("Einstellungen · Lokale Aussprache · Design · ZIP-Update (Ctrl+,)")
        self.btn_settings.setFixedSize(34, 32)
        self.btn_settings.setStyleSheet("padding: 0px;")
        self.btn_settings.clicked.connect(lambda: self.open_settings(0))

        self.btn_lang = QPushButton("عربي")
        self.btn_lang.setProperty("class", "pillBtn")
        self.btn_lang.setProperty("active", "true")
        self.btn_lang.clicked.connect(self._toggle_language)

        top_lay.addWidget(self.lbl_progress)
        top_lay.addWidget(self.chk_slow)
        top_lay.addWidget(self.btn_network)
        top_lay.addWidget(self.btn_recitation)
        top_lay.addWidget(self.btn_settings)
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
        self.view_levelb = LevelBView(self.store, self.audio)
        self.view_levelc = LevelCView(self.store, self.audio)
        self.view_quran = QuranStoriesView(self.store, self.audio)
        self.view_training = TrainingView(self.store, self.audio)

        for v in (
            self.view_art,
            self.view_carousel,
            self.view_pairs,
            self.view_quiz,
            self.view_studio,
            self.view_level2,
            self.view_levelb,
            self.view_levelc,
            self.view_quran,
            self.view_training,
        ):
            self.stack.addWidget(v)
        outer.addWidget(self.stack, 1)

        # Status Footer
        diag = self.audio.voice_diagnostics()
        self.statusBar().showMessage(
            f"Bereit · Bayan v{get_version()} · 100 % Lokal-Sprachpaket ({diag['bundled_count']} MP3s vorinstalliert)"
        )
        self.audio.status_changed.connect(self.statusBar().showMessage)
        self.audio.playback_error.connect(self._on_audio_error)

        # Cross-view Signals
        self.view_art.open_letter_in_carousel.connect(self._open_letter_in_carousel)
        self.view_art.progress_changed.connect(self._update_progress_pill)
        self.view_carousel.jump_to_articulation.connect(self._jump_to_articulation)
        self.view_carousel.back_to_tableau.connect(self._back_to_letter_tableau)
        self.view_carousel.progress_changed.connect(self._update_progress_pill)
        self.view_pairs.launch_carousel.connect(self._launch_custom_carousel)
        self.view_quiz.progress_changed.connect(self._update_progress_pill)
        self.view_studio.template_updated.connect(self._on_template_updated)
        self.view_level2.progress_changed.connect(self._update_progress_pill)
        self.view_levelb.progress_changed.connect(self._update_progress_pill)
        self.view_levelc.progress_changed.connect(self._update_progress_pill)
        self.view_levelc.open_recitation_studio.connect(self.open_recitation_studio)
        self.view_quran.progress_changed.connect(self._update_progress_pill)

        self._apply_language()
        self.view_art.set_dark_mode(self.theme_name == "dark")
        self.view_levelb.set_dark_mode(self.theme_name == "dark")
        self.view_levelc.set_dark_mode(self.theme_name == "dark")
        self.view_quran.set_dark_mode(self.theme_name == "dark")
        self.view_training.set_theme(self.theme_name)
        self._on_network_toggled(self.network_enabled)
        self._update_progress_pill()
        self.switch_tab(0)

    # ------------------------------------------------------------------ Top Menu Bar
    def _build_menu_bar(self) -> None:
        mb = self.menuBar()
        mb.setNativeMenuBar(False)  # Always show sleek styled menu bar right inside the window!

        # 1. Datei (File & Direct ZIP Updates)
        self.menu_file = mb.addMenu("Datei")

        self.act_zip_update = QAction("📦 Aus ZIP-Datei aktualisieren…", self)
        self.act_zip_update.setShortcut(QKeySequence("Ctrl+U"))
        self.act_zip_update.triggered.connect(self._quick_zip_update)
        self.menu_file.addAction(self.act_zip_update)

        self.act_zip_export = QAction("📤 Aktuelle Version als ZIP exportieren…", self)
        self.act_zip_export.triggered.connect(self._quick_export_zip)
        self.menu_file.addAction(self.act_zip_export)

        self.act_zip_center = QAction("↺ Backups && URL-Update öffnen…", self)
        self.act_zip_center.triggered.connect(lambda: self.open_settings(2))
        self.menu_file.addAction(self.act_zip_center)

        self.menu_file.addSeparator()

        self.act_quit = QAction("Beenden", self)
        self.act_quit.setShortcut(QKeySequence.StandardKey.Quit)
        self.act_quit.triggered.connect(self.close)
        self.menu_file.addAction(self.act_quit)

        # 2. Einstellungen (Settings, Voice/Hugging Face, Themes, Language, Network)
        self.menu_settings = mb.addMenu("Einstellungen")

        self.act_open_settings = QAction("⚙ Einstellungen öffnen…", self)
        self.act_open_settings.setShortcut(QKeySequence("Ctrl+,"))
        self.act_open_settings.triggered.connect(lambda: self.open_settings(0))
        self.menu_settings.addAction(self.act_open_settings)

        self.act_voice_hf = QAction("🔊 Stimme && Hugging Face einrichten…", self)
        self.act_voice_hf.triggered.connect(lambda: self.open_settings(0))
        self.menu_settings.addAction(self.act_voice_hf)

        self.menu_settings.addSeparator()

        self.act_theme_warm = QAction("☀ Design: Figma Editorial (Hell)", self)
        self.act_theme_warm.triggered.connect(lambda: self.apply_theme("warm"))
        self.menu_settings.addAction(self.act_theme_warm)

        self.act_theme_dark = QAction("🌙 Design: Figma Studio (Dunkel)", self)
        self.act_theme_dark.triggered.connect(lambda: self.apply_theme("dark"))
        self.menu_settings.addAction(self.act_theme_dark)

        self.act_theme_oasis = QAction("🌿 Design: Figma Oase (Smaragd)", self)
        self.act_theme_oasis.triggered.connect(lambda: self.apply_theme("oasis"))
        self.menu_settings.addAction(self.act_theme_oasis)

        self.menu_settings.addSeparator()

        self.act_toggle_lang = QAction("🌐 Sprache wechseln (DE ↔ عربي)", self)
        self.act_toggle_lang.triggered.connect(self._toggle_language)
        self.menu_settings.addAction(self.act_toggle_lang)

        self.act_toggle_slow = QAction("🐢 Langsame Aussprache (0,65×)", self)
        self.act_toggle_slow.setCheckable(True)
        self.act_toggle_slow.toggled.connect(lambda on: self.chk_slow.setChecked(on))
        self.menu_settings.addAction(self.act_toggle_slow)

        self.act_toggle_net = QAction("📡 Optionale Netzwerk-Funktionen", self)
        self.act_toggle_net.setCheckable(True)
        self.act_toggle_net.setChecked(self.network_enabled)
        self.act_toggle_net.toggled.connect(lambda on: self.btn_network.setChecked(on))
        self.menu_settings.addAction(self.act_toggle_net)

        # 3. Ansicht (Recitation & Auto-Typing Studio + Quick Jump to Modules)
        self.menu_view = mb.addMenu("Ansicht")

        self.act_recitation_studio = QAction("🎙 Rezitations- && Auto-Tipp-Studio…", self)
        self.act_recitation_studio.setShortcut(QKeySequence("Ctrl+R"))
        self.act_recitation_studio.triggered.connect(lambda: self.open_recitation_studio())
        self.menu_view.addAction(self.act_recitation_studio)
        self.menu_view.addSeparator()

        for idx, label in enumerate([
            "1 · Artikulation && Schreiben",
            "2 · Großbild-Karussell",
            "3 · Wortpaare && Gruppen",
            "4 · Üben && Quiz",
            "5 · Template && Medien",
            "6 · Stufe 2 (100 Comics && Sprüche)",
            "7 · Stufe B (Grammatik && 30 Nasreddin-Anekdoten)",
            "8 · Stufe C (Sharḥ Ibn ʿAqīl · Lyrik-Karussell · 68 Kapitel)",
            "9 · Koran-Geschichten (30 Vollversionen · Visual-Novel-Kino · Gelehrten-Analyse)",
            "10 · Wörter-Training (Karten, Diktat, Schreiben, Sprechen, Wiederholen)",
        ]):
            act = QAction(label, self)
            act.triggered.connect(lambda _=False, i=idx: self.switch_tab(i))
            self.menu_view.addAction(act)

        # 4. Hilfe (Audio Test & About)
        self.menu_help = mb.addMenu("Hilfe")

        self.act_test_audio = QAction("🔊 Aussprache testen (Arabisch)", self)
        self.act_test_audio.triggered.connect(
            lambda: self.audio.play_arabic("السَّلَامُ عَلَيْكُمْ! أَهْلًا بِكَ فِي بَيَان.")
        )
        self.menu_help.addAction(self.act_test_audio)

        self.act_about = QAction(f"Über Bayan v{get_version()}", self)
        self.act_about.triggered.connect(self._show_about)
        self.menu_help.addAction(self.act_about)

    def _update_menu_labels(self) -> None:
        if self.lang == "ar":
            self.menu_file.setTitle("ملف")
            self.menu_settings.setTitle("الإعدادات")
            self.menu_view.setTitle("العرض")
            self.menu_help.setTitle("مساعدة")
            self.act_zip_update.setText("📦 تحديث البرنامج من ملف ZIP…")
            self.act_zip_export.setText("📤 تصدير النسخة الحالية كملف ZIP…")
            self.act_zip_center.setText("↺ النسخ الاحتياطية والتحديث عبر رابط…")
            self.act_quit.setText("خروج")
            self.act_open_settings.setText("⚙ فتح الإعدادات…")
            self.act_voice_hf.setText("🔊 إعداد الصوت وHugging Face…")
            self.act_toggle_lang.setText("🌐 تبديل اللغة (عربي ↔ DE)")
            self.act_recitation_studio.setText("🎙 استوديو الإلقاء والكتابة التلقائية…")
        else:
            self.menu_file.setTitle("Datei")
            self.menu_settings.setTitle("Einstellungen")
            self.menu_view.setTitle("Ansicht")
            self.menu_help.setTitle("Hilfe")
            self.act_zip_update.setText("📦 Aus ZIP-Datei aktualisieren…")
            self.act_zip_export.setText("📤 Aktuelle Version als ZIP exportieren…")
            self.act_zip_center.setText("↺ Backups && URL-Update öffnen…")
            self.act_quit.setText("Beenden")
            self.act_open_settings.setText("⚙ Einstellungen öffnen…")
            self.act_voice_hf.setText("🔊 Stimme && Hugging Face einrichten…")
            self.act_toggle_lang.setText("🌐 Sprache wechseln (DE ↔ عربي)")
            self.act_recitation_studio.setText("🎙 Rezitations- && Auto-Tipp-Studio…")

    # ------------------------------------------------------------------ Settings, Recitation Studio, Themes & ZIP Actions
    def open_recitation_studio(self, source: str = "levelc", item_id: str = "") -> None:
        """Open the dedicated Recitation & Slow Computer Auto-Typing Studio window."""
        dlg = RecitationStudioDialog(
            self.store,
            self.audio,
            initial_source=source or "levelc",
            initial_item_id=item_id or "",
            lang=self.lang,
            parent=self,
        )
        dlg.setStyleSheet(self.styleSheet())
        dlg.exec()

    def open_settings(self, initial_tab: int = 0) -> None:
        dlg = SettingsDialog(self.audio, initial_tab=initial_tab, parent=self)
        dlg.settings_applied.connect(self._on_settings_applied)
        dlg.zip_updated.connect(self._on_template_updated)
        dlg.exec()

    def _on_settings_applied(self, cfg: dict[str, Any]) -> None:
        new_theme = str(cfg.get("theme", self.theme_name))
        if new_theme != self.theme_name:
            self.apply_theme(new_theme, save=False)
        new_lang = str(cfg.get("lang", self.lang))
        if new_lang != self.lang:
            self.lang = new_lang
            self._apply_language()
        new_net = bool(cfg.get("network_enabled", self.network_enabled))
        if new_net != self.network_enabled:
            self.btn_network.setChecked(new_net)
        self.statusBar().showMessage(
            f"Einstellungen gespeichert · Stimme: {self.audio.voice_engine.upper()} · Modell: {self.audio.hf_model}"
        )

    def apply_theme(self, theme_name: str, *, save: bool = True) -> None:
        self.theme_name = theme_name
        self.setStyleSheet(get_stylesheet(theme_name))
        is_dark = (theme_name == "dark")
        if hasattr(self, "view_art"):
            self.view_art.set_dark_mode(is_dark)
        if hasattr(self, "view_levelb"):
            self.view_levelb.set_dark_mode(is_dark)
        if hasattr(self, "view_levelc"):
            self.view_levelc.set_dark_mode(is_dark)
        if hasattr(self, "view_quran"):
            self.view_quran.set_dark_mode(is_dark)
        if hasattr(self, "view_training"):
            self.view_training.set_theme(theme_name)
        if save:
            save_settings({"theme": theme_name})
        self.statusBar().showMessage(f"Design gewechselt: {theme_name.capitalize()}")

    def _quick_zip_update(self) -> None:
        fp, _ = QFileDialog.getOpenFileName(
            self, "Bayan Update-ZIP auswählen", str(Path.home()), "ZIP-Archive (*.zip)"
        )
        if not fp:
            return
        try:
            res = apply_zip_update(Path(fp))
            self._on_template_updated()
            QMessageBox.information(
                self,
                "ZIP-Update erfolgreich",
                f"Bayan wurde erfolgreich auf v{res['new_version']} aktualisiert!\n"
                f"Aktualisierte Dateien: {res['updated_files_count']}\n"
                f"Automatisches Backup: {res.get('backup_file')}\n\n"
                "Lernfortschritt, Einstellungen und Audio-Cache wurden beibehalten.",
            )
        except Exception as exc:
            QMessageBox.warning(self, "ZIP-Update fehlgeschlagen", str(exc))

    def _quick_export_zip(self) -> None:
        default_name = str(Path.home() / f"bayan-arabic-v{get_version()}.zip")
        fp, _ = QFileDialog.getSaveFileName(self, "Release-ZIP speichern", default_name, "ZIP-Archiv (*.zip)")
        if not fp:
            return
        try:
            info = build_release_zip(output_path=Path(fp))
            QMessageBox.information(
                self,
                "Release-ZIP erstellt",
                f"Gespeichert unter:\n{info['path']}\n({info['files_count']} Dateien · {info['size_bytes'] / 1024:.1f} KB)",
            )
        except Exception as exc:
            QMessageBox.warning(self, "Export fehlgeschlagen", str(exc))

    def _on_audio_error(self, msg: str) -> None:
        self.statusBar().showMessage(msg)

    def _show_about(self) -> None:
        d = self.audio.voice_diagnostics()
        QMessageBox.information(
            self,
            f"Über Bayan v{get_version()}",
            f"<b>Bayan (بَيَان) v{get_version()}</b> — Figma-UI Edition<br>"
            "Modernes 100 % Offline-First Python-Qt6-Lernprogramm für Arabisch.<br><br>"
            "• <b>Stufe 1</b>: Großes 28-Buchstaben-Tablo mit Kreis-Hover-Vorschau, 91 echte Fotos, Kurz→Lang Auto-Sound-Karussell & Quiz<br>"
            "• <b>Stufe 2</b>: 100 animierte Comic-Dialoge, 100 berühmte Sprüche, Schreiben, Lückentext & 100-%-Check<br>"
            "• <b>Stufe B</b>: 6 langsame Grammatik-Lektionen, Mindmaps & 30 animierte Mullah-Nasreddin-Anekdoten (جُحَا)<br>"
            "• <b>Stufe C</b>: Komplettes Werk <i>Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik</i> (12 Teile · 68 Kapitel · 134 Verse · Themen-Lyrik-Karussell · Live-Editor · Mindmaps)<br>"
            "• <b>Koran-Geschichten</b>: 30 vollständige koranische Geschichten (240 animierte Szenen im Visual-Novel-Kino) mit Audio-Highlighter, Auto-Film & Gelehrten-Wort-Hover (Ibn ʿAqīl · al-Chalīl · as-Suyūṭī · ar-Rāghib · Sībawaih · Ibn Hischām)<br>"
            "• <b>Rezitations- & Auto-Tipp-Studio</b>: Menüfenster (<code>Ctrl+R</code>) mit langsamem Computer-Auto-Tippen & leuchtender Arabisch-Tastatur<br>"
            f"• <b>Menschenähnliche Neural-Stimme (100 % lokal)</b>: {d['bundled_count']} vorinstallierte MP3-Aussprachen ({d['bundled_mb']} MB)",
        )

    # ------------------------------------------------------------------ Navigation & Language
    def switch_tab(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _toggle_language(self) -> None:
        self.lang = "ar" if self.lang == "de" else "de"
        save_settings({"lang": self.lang})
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
        self._update_menu_labels()

        nav_keys = ["navArt", "navCarousel", "navPairs", "navQuiz", "navStudio", "navLevel2", "navLevelB", "navLevelC", "navQuran", "navTraining"]
        for btn, key in zip(self.nav_buttons, nav_keys):
            btn.setText(tr(self.lang, key))

        for v in (
            self.view_art,
            self.view_carousel,
            self.view_pairs,
            self.view_quiz,
            self.view_studio,
            self.view_level2,
            self.view_levelb,
            self.view_levelc,
            self.view_quran,
            self.view_training,
        ):
            v.set_language(self.lang)

    def _on_slow_toggled(self, checked: bool) -> None:
        self.audio.slow_mode = checked
        if self.act_toggle_slow.isChecked() != checked:
            self.act_toggle_slow.blockSignals(True)
            self.act_toggle_slow.setChecked(checked)
            self.act_toggle_slow.blockSignals(False)

    def _on_network_toggled(self, checked: bool) -> None:
        self.network_enabled = checked
        self.audio.network_enabled = checked
        save_settings({"network_enabled": checked})
        if self.act_toggle_net.isChecked() != checked:
            self.act_toggle_net.blockSignals(True)
            self.act_toggle_net.setChecked(checked)
            self.act_toggle_net.blockSignals(False)
        self.btn_network.setText(tr(self.lang, "netOn" if checked else "netOff"))
        self.btn_network.setProperty("class", "tealBtn" if checked else "secondaryBtn")
        self.btn_network.style().unpolish(self.btn_network)
        self.btn_network.style().polish(self.btn_network)
        self.view_studio.set_network_enabled(checked)
        self.statusBar().showMessage(
            "Netzwerk-Option aktiviert (URL-Downloads & Web-Server verfügbar)"
            if checked
            else "Offline-Modus aktiv — 100 % lokales Sprachpaket bereit"
        )

    def resizeEvent(self, event) -> None:
        # In narrow windows the navigation needs the room more than the progress numbers.
        self.lbl_progress.setVisible(event.size().width() >= 1560)
        super().resizeEvent(event)

    def _update_progress_pill(self) -> None:
        prog = self.store.get_progress()
        m = len(prog.get("mastered_letters", []))
        s = len(prog.get("completed_stories", []))
        b = len(prog.get("completed_nasreddin", []))
        c = len(prog.get("completed_ibnaqil", []))
        q = len(prog.get("completed_quran_stories", []))
        self.lbl_progress.setText(f"{m}/28 · {s}/100 · {b}/30 · {c}/68 · {q}/30 ✓")

    def _open_letter_in_carousel(self, letter_id: str, word_id: str) -> None:
        self.view_carousel.load_deck(
            CarouselFilterRequest(letter_ids=[letter_id]),
            jump_word_id=word_id,
            auto_play=True,
        )
        self.switch_tab(1)

    def _jump_to_articulation(self, letter_id: str) -> None:
        self.view_art.select_letter(letter_id, show_anatomy=True)
        self.switch_tab(0)

    def _back_to_letter_tableau(self) -> None:
        self.view_art.set_mode(0)
        self.switch_tab(0)

    def _launch_custom_carousel(self, req: CarouselFilterRequest) -> None:
        self.view_carousel.load_deck(req, auto_play=True)
        self.switch_tab(1)

    def _on_template_updated(self) -> None:
        self.store.reload()
        self.view_art.refresh()
        self.view_carousel.load_deck(CarouselFilterRequest())
        self.view_pairs.refresh()
        self.view_quiz.refresh_labels()
        self.view_level2.refresh()
        self.view_levelb.refresh()
        self.view_levelc.refresh()
        self.view_quran.refresh()
        self.view_training.refresh()
        self._update_progress_pill()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        focused = self.focusWidget()
        in_editor = isinstance(focused, (QLineEdit, QPlainTextEdit, QTextEdit))
        if not in_editor and self.stack.currentIndex() == 1:
            if event.key() == Qt.Key.Key_Right:
                self.view_carousel.step(-1 if self.lang == "ar" else 1)
                return
            if event.key() == Qt.Key.Key_Left:
                self.view_carousel.step(1 if self.lang == "ar" else -1)
                return
            if event.key() == Qt.Key.Key_Space:
                self.view_carousel.play_active_word()
                return
        elif (
            not in_editor
            and self.stack.currentIndex() == 7
            and self.view_levelc._active_subtab == 0
            and not self.view_levelc._verse_edit_mode
        ):
            if event.key() == Qt.Key.Key_Right:
                self.view_levelc._step_carousel(-1 if self.lang == "ar" else 1)
                return
            if event.key() == Qt.Key.Key_Left:
                self.view_levelc._step_carousel(1 if self.lang == "ar" else -1)
                return
        elif not in_editor and self.stack.currentIndex() == 8:
            if event.key() == Qt.Key.Key_Right:
                self.view_quran.step_scene(-1 if self.lang == "ar" else 1)
                return
            if event.key() == Qt.Key.Key_Left:
                self.view_quran.step_scene(1 if self.lang == "ar" else -1)
                return
            if event.key() == Qt.Key.Key_Space:
                self.view_quran.play_current_scene(auto_movie=False)
                return
        super().keyPressEvent(event)

    def closeEvent(self, event) -> None:
        self.view_studio._stop_web_server()
        super().closeEvent(event)
