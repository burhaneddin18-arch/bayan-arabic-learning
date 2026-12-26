"""
Modern Tabbed Settings & ZIP-Update Dialog for Bayan v5.0.0.
Accessible from the top menu bar ('Einstellungen' / 'Datei -> Aus ZIP aktualisieren') or the gear icon.
Covers:
  1. Voice & Hugging Face Neural TTS (facebook/mms-tts-ara local & API, token, speed, volume, diagnostics, live test)
  2. Appearance & Language (Warm Editorial, Modern Slate Dark, Oasis + DE/AR RTL)
  3. Network & Safe ZIP Updates (Local ZIP install, optional URL ZIP install, Release ZIP export, Backup Rollback)
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPushButton,
    QSlider,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.settings_store import HF_MODEL_PRESETS, load_settings, save_settings
from app.updater import (
    apply_zip_update,
    build_release_zip,
    fetch_and_apply_zip_url,
    get_version,
    list_backups,
    rollback_to_backup,
)
from qt_app.audio_engine import OfflineAudioEngine


class _HfInstallWorker(QThread):
    """Installs transformers + torch and pre-downloads the chosen Hugging Face Arabic TTS model."""

    progress = Signal(str)
    done = Signal(bool, str)

    def __init__(self, model_id: str) -> None:
        super().__init__()
        self.model_id = model_id

    def run(self) -> None:
        try:
            self.progress.emit("Prüfe/Installiere 'transformers' & 'torch' (Hugging Face Lokal)…")
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "--quiet", "transformers", "torch"],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=600,
            )
            self.progress.emit(f"Lade Hugging Face Sprachmodell '{self.model_id}' herunter…")
            from transformers import AutoTokenizer, VitsModel  # type: ignore

            AutoTokenizer.from_pretrained(self.model_id)
            VitsModel.from_pretrained(self.model_id)
            self.done.emit(True, f"Hugging Face Modell '{self.model_id}' erfolgreich lokal installiert! Jetzt 100 % offline nutzbar.")
        except Exception as exc:
            self.done.emit(False, f"Installation nicht abgeschlossen: {exc}")


class SettingsDialog(QDialog):
    """Central Settings, Hugging Face Voice Setup, Theme Switcher, and ZIP Updater Dialog."""

    settings_applied = Signal(dict)
    zip_updated = Signal()

    def __init__(
        self,
        audio: OfflineAudioEngine,
        *,
        initial_tab: int = 0,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.audio = audio
        self.cfg = load_settings()
        self._install_worker: _HfInstallWorker | None = None

        self.setWindowTitle("Einstellungen · Stimme (Hugging Face) · Design · ZIP-Update")
        self.setMinimumSize(680, 560)
        self.resize(720, 600)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(12)

        head = QHBoxLayout()
        lbl_h = QLabel("⚙ Bayan Einstellungen & Update-Zentrale")
        lbl_h.setProperty("class", "h2")
        lbl_ver = QLabel(f"v{get_version()}")
        lbl_ver.setProperty("class", "badgeCedar")
        head.addWidget(lbl_h, 1)
        head.addWidget(lbl_ver)
        root.addLayout(head)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_voice_tab(), "🔊 Stimme && Hugging Face")
        self.tabs.addTab(self._build_appearance_tab(), "🎨 Design && Sprache")
        self.tabs.addTab(self._build_zip_tab(), "📦 ZIP-Update && Netzwerk")
        self.tabs.setCurrentIndex(initial_tab)
        root.addWidget(self.tabs, 1)

        # Bottom action buttons
        foot = QHBoxLayout()
        foot.addStretch(1)
        btn_cancel = QPushButton("Schließen")
        btn_cancel.setProperty("class", "secondaryBtn")
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton("✓ Einstellungen speichern && anwenden")
        btn_save.setProperty("class", "primaryBtn")
        btn_save.clicked.connect(self._save_and_apply)

        foot.addWidget(btn_cancel)
        foot.addWidget(btn_save)
        root.addLayout(foot)

        self._refresh_diagnostics()
        self._refresh_backups()

    # ------------------------------------------------------------------ Tab 1: Voice & Hugging Face
    def _build_voice_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)

        form = QFormLayout()
        form.setSpacing(8)

        self.cmb_engine = QComboBox()
        engines = [
            ("auto", "Auto — Vorinstalliertes 100-%-Lokal-Sprachpaket (Empfohlen)"),
            ("bundled", "Nur lokales Sprachpaket (100 % Offline · kein Download)"),
            ("espeak", "Offline espeak-ng (Arabisch lokal)"),
            ("system", "System-Stimme (Windows SAPI / macOS Majed)"),
            ("hf_local", "Hugging Face Neural Lokal (facebook/mms-tts-ara)"),
            ("hf_api", "Hugging Face Neural API (Online + Offline-Cache)"),
            ("gtts", "Optional Online gTTS (Google TTS)"),
        ]
        for key, label in engines:
            self.cmb_engine.addItem(label, key)
        idx = self.cmb_engine.findData(self.cfg.get("voice_engine", "auto"))
        if idx >= 0:
            self.cmb_engine.setCurrentIndex(idx)
        form.addRow("Sprach-Engine:", self.cmb_engine)

        self.cmb_hf_model = QComboBox()
        self.cmb_hf_model.setEditable(True)
        for mid, label in HF_MODEL_PRESETS:
            self.cmb_hf_model.addItem(f"{mid}  —  {label}", mid)
        cur_model = str(self.cfg.get("hf_model", "facebook/mms-tts-ara"))
        midx = self.cmb_hf_model.findData(cur_model)
        if midx >= 0:
            self.cmb_hf_model.setCurrentIndex(midx)
        else:
            self.cmb_hf_model.setEditText(cur_model)
        form.addRow("Hugging Face Modell:", self.cmb_hf_model)

        tok_row = QHBoxLayout()
        self.inp_hf_token = QLineEdit(str(self.cfg.get("hf_token", "")))
        self.inp_hf_token.setEchoMode(QLineEdit.EchoMode.Password)
        self.inp_hf_token.setPlaceholderText("Optional: hf_... Token (für Hugging Face Inference API)")
        self.chk_show_tok = QCheckBox("Anzeigen")
        self.chk_show_tok.toggled.connect(
            lambda on: self.inp_hf_token.setEchoMode(
                QLineEdit.EchoMode.Normal if on else QLineEdit.EchoMode.Password
            )
        )
        tok_row.addWidget(self.inp_hf_token, 1)
        tok_row.addWidget(self.chk_show_tok)
        form.addRow("HF Access Token:", tok_row)

        # Speed slider
        sp_row = QHBoxLayout()
        self.sld_speed = QSlider(Qt.Orientation.Horizontal)
        self.sld_speed.setRange(60, 125)
        self.sld_speed.setValue(int(round(float(self.cfg.get("speech_rate", 1.0)) * 100)))
        self.lbl_speed_val = QLabel(f"{self.sld_speed.value() / 100.0:.2f}×")
        self.sld_speed.valueChanged.connect(lambda v: self.lbl_speed_val.setText(f"{v / 100.0:.2f}×"))
        sp_row.addWidget(self.sld_speed, 1)
        sp_row.addWidget(self.lbl_speed_val)
        form.addRow("Sprechtempo:", sp_row)

        # Volume slider
        vol_row = QHBoxLayout()
        self.sld_vol = QSlider(Qt.Orientation.Horizontal)
        self.sld_vol.setRange(0, 100)
        self.sld_vol.setValue(int(round(float(self.cfg.get("volume", 0.95)) * 100)))
        self.lbl_vol_val = QLabel(f"{self.sld_vol.value()} %")
        self.sld_vol.valueChanged.connect(lambda v: self.lbl_vol_val.setText(f"{v} %"))
        vol_row.addWidget(self.sld_vol, 1)
        vol_row.addWidget(self.lbl_vol_val)
        form.addRow("Lautstärke:", vol_row)

        lay.addLayout(form)

        # Action row: Test voice, install local HF model, clear cache
        act_row = QHBoxLayout()
        act_row.setSpacing(8)
        self.btn_test_voice = QPushButton("🔊 Aussprache testen")
        self.btn_test_voice.setProperty("class", "tealBtn")
        self.btn_test_voice.clicked.connect(self._test_voice)

        self.btn_install_hf = QPushButton("⬇ Hugging Face Modell lokal laden")
        self.btn_install_hf.setProperty("class", "secondaryBtn")
        self.btn_install_hf.clicked.connect(self._install_hf_local)

        self.btn_clear_cache = QPushButton("Cache leeren")
        self.btn_clear_cache.setProperty("class", "secondaryBtn")
        self.btn_clear_cache.clicked.connect(self._clear_cache)

        act_row.addWidget(self.btn_test_voice)
        act_row.addWidget(self.btn_install_hf)
        act_row.addWidget(self.btn_clear_cache)
        lay.addLayout(act_row)

        # Diagnostics box
        diag_box = QFrame()
        diag_box.setProperty("class", "softBox")
        db_lay = QVBoxLayout(diag_box)
        db_lay.setContentsMargins(12, 10, 12, 10)
        db_lay.setSpacing(4)
        lbl_dt = QLabel("Audio- & Hugging-Face-Status")
        lbl_dt.setProperty("class", "h3")
        self.lbl_diag = QLabel()
        self.lbl_diag.setWordWrap(True)
        self.lbl_diag.setProperty("class", "muted")
        self.lbl_voice_msg = QLabel()
        self.lbl_voice_msg.setWordWrap(True)
        self.lbl_voice_msg.setProperty("class", "h3")
        db_lay.addWidget(lbl_dt)
        db_lay.addWidget(self.lbl_diag)
        db_lay.addWidget(self.lbl_voice_msg)
        lay.addWidget(diag_box)
        lay.addStretch(1)
        return w

    # ------------------------------------------------------------------ Tab 2: Appearance & Language
    def _build_appearance_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(12)

        form = QFormLayout()
        form.setSpacing(10)

        self.cmb_theme = QComboBox()
        self.cmb_theme.addItem("Warm Editorial (Hell — Papier & Terrakotta)", "warm")
        self.cmb_theme.addItem("Modern Slate (Dunkel — Dark Mode)", "dark")
        self.cmb_theme.addItem("Oase Modern (Hell — Smaragd & Blau)", "oasis")
        tidx = self.cmb_theme.findData(self.cfg.get("theme", "warm"))
        if tidx >= 0:
            self.cmb_theme.setCurrentIndex(tidx)
        form.addRow("App-Design:", self.cmb_theme)

        self.cmb_lang = QComboBox()
        self.cmb_lang.addItem("Deutsch (DE · Links nach Rechts)", "de")
        self.cmb_lang.addItem("العربية (AR · Rechts nach Links / RTL)", "ar")
        lidx = self.cmb_lang.findData(self.cfg.get("lang", "de"))
        if lidx >= 0:
            self.cmb_lang.setCurrentIndex(lidx)
        form.addRow("Benutzeroberfläche:", self.cmb_lang)

        self.chk_auto_comic = QCheckBox("Comic-Animation automatisch abspielen")
        self.chk_auto_comic.setChecked(bool(self.cfg.get("auto_play_comic", True)))
        form.addRow("Comic-Bühne:", self.chk_auto_comic)

        lay.addLayout(form)

        tip = QFrame()
        tip.setProperty("class", "hintBox")
        t_lay = QVBoxLayout(tip)
        t_lay.setContentsMargins(12, 10, 12, 10)
        lbl_t = QLabel(
            "Tipp: Du kannst Design (Hell/Dunkel/Oase), Sprache (DE ↔ عربي) und Netzwerk-Modus jederzeit auch direkt über die obere Menüleiste «Einstellungen» umschalten."
        )
        lbl_t.setWordWrap(True)
        t_lay.addWidget(lbl_t)
        lay.addWidget(tip)
        lay.addStretch(1)
        return w

    # ------------------------------------------------------------------ Tab 3: Network & ZIP Update
    def _build_zip_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)

        self.chk_network = QCheckBox(
            "Optionale Netzwerk-Funktionen aktivieren (für Hugging Face API && ZIP-Updates per URL)"
        )
        self.chk_network.setChecked(bool(self.cfg.get("network_enabled", False)))
        self.chk_network.toggled.connect(self._update_net_controls)
        lay.addWidget(self.chk_network)

        # Local ZIP Update Box (works 100% offline!)
        local_box = QFrame()
        local_box.setProperty("class", "softBox")
        lb_lay = QVBoxLayout(local_box)
        lb_lay.setContentsMargins(12, 10, 12, 10)
        lb_lay.setSpacing(8)
        lbl_lu = QLabel("Programm aus lokaler ZIP-Datei aktualisieren (100 % Offline)")
        lbl_lu.setProperty("class", "h3")
        lb_lay.addWidget(lbl_lu)
        lbl_lu_sub = QLabel(
            "Erstellt automatisch ein Backup in backups/ und behält deinen Lernfortschritt, deine Einstellungen und den Hugging-Face-Audio-Cache!"
        )
        lbl_lu_sub.setWordWrap(True)
        lbl_lu_sub.setProperty("class", "muted")
        lb_lay.addWidget(lbl_lu_sub)

        btn_row = QHBoxLayout()
        btn_install_zip = QPushButton("📦 Lokale ZIP-Datei auswählen && updaten…")
        btn_install_zip.setProperty("class", "primaryBtn")
        btn_install_zip.clicked.connect(self._install_local_zip)

        btn_export_zip = QPushButton("📤 Aktuelle Version als ZIP exportieren…")
        btn_export_zip.setProperty("class", "secondaryBtn")
        btn_export_zip.clicked.connect(self._export_release_zip)

        btn_row.addWidget(btn_install_zip)
        btn_row.addWidget(btn_export_zip)
        lb_lay.addLayout(btn_row)
        lay.addWidget(local_box)

        # Optional URL ZIP Update
        url_row = QHBoxLayout()
        self.inp_zip_url = QLineEdit()
        self.inp_zip_url.setPlaceholderText(
            "https://github.com/burhaneddin18-arch/bayan-arabic-learning/archive/refs/tags/v5.0.0.zip"
        )
        self.btn_zip_url = QPushButton("🌐 Von URL updaten")
        self.btn_zip_url.setProperty("class", "tealBtn")
        self.btn_zip_url.clicked.connect(self._install_zip_from_url)
        url_row.addWidget(self.inp_zip_url, 1)
        url_row.addWidget(self.btn_zip_url)
        lay.addLayout(url_row)

        # Backups & Rollback
        lbl_bk = QLabel("Gespeicherte Backups (1-Klick-Wiederherstellung):")
        lbl_bk.setProperty("class", "h3")
        lay.addWidget(lbl_bk)

        self.list_backups = QListWidget()
        self.list_backups.setMaximumHeight(110)
        lay.addWidget(self.list_backups)

        bk_row = QHBoxLayout()
        btn_rollback = QPushButton("↺ Ausgewähltes Backup wiederherstellen")
        btn_rollback.setProperty("class", "secondaryBtn")
        btn_rollback.clicked.connect(self._rollback_selected)
        bk_row.addWidget(btn_rollback)
        bk_row.addStretch(1)
        lay.addLayout(bk_row)

        self.lbl_zip_status = QLabel()
        self.lbl_zip_status.setWordWrap(True)
        self.lbl_zip_status.setProperty("class", "muted")
        lay.addWidget(self.lbl_zip_status)

        self._update_net_controls(self.chk_network.isChecked())
        return w

    # ------------------------------------------------------------------ Helpers & Actions
    def _current_hf_model(self) -> str:
        idx = self.cmb_hf_model.currentIndex()
        data = self.cmb_hf_model.itemData(idx) if idx >= 0 else None
        raw = self.cmb_hf_model.currentText().strip()
        if data and raw.startswith(str(data)):
            return str(data)
        return raw.split("—")[0].strip() or "facebook/mms-tts-ara"

    def _collect_settings(self) -> dict[str, Any]:
        return {
            "voice_engine": self.cmb_engine.currentData() or "auto",
            "hf_model": self._current_hf_model(),
            "hf_token": self.inp_hf_token.text().strip(),
            "speech_rate": round(self.sld_speed.value() / 100.0, 2),
            "volume": round(self.sld_vol.value() / 100.0, 2),
            "theme": self.cmb_theme.currentData() or "warm",
            "lang": self.cmb_lang.currentData() or "de",
            "network_enabled": self.chk_network.isChecked(),
            "auto_play_comic": self.chk_auto_comic.isChecked(),
        }

    def _save_and_apply(self) -> None:
        updated = save_settings(self._collect_settings())
        self.audio.apply_settings(updated)
        self.settings_applied.emit(updated)
        self.accept()

    def _refresh_diagnostics(self) -> None:
        d = self.audio.voice_diagnostics()
        bc = d.get("bundled_count", 0)
        bmb = d.get("bundled_mb", 0.0)
        lines = [
            f"{'✓' if bc > 0 else '○'} Vorinstalliertes 100-%-Lokal-Sprachpaket: {bc} arabische MP3-Aussprachen ({bmb} MB · kein Download nötig!)",
            f"{'✓' if d['espeak'] else '○'} Offline espeak-ng: {d['espeak_path'] if d['espeak'] else 'Optional (nicht erforderlich dank lokalem Sprachpaket)'}",
            f"{'✓' if d['os_native'] else '○'} System-Stimme (Windows SAPI / macOS): {'Verfügbar' if d['os_native'] else 'Linux'}",
            f"{'✓' if d['hf_local'] else '○'} Hugging Face Lokal (optional): {'Bereit' if d['hf_local'] else 'Optional über Button oben'}",
            f"💾 Zusätzlicher Offline-Audio-Cache: {d['cache_count']} Dateien ({d['cache_kb']} KB)",
        ]
        self.lbl_diag.setText("\n".join(lines))

    def _test_voice(self) -> None:
        cfg = save_settings(self._collect_settings())
        self.audio.apply_settings(cfg)
        self.settings_applied.emit(cfg)
        self._refresh_diagnostics()
        self.lbl_voice_msg.setText("Spiele Test-Aussprache ab: «السَّلَامُ عَلَيْكُمْ! مَرْحَبًا بِكَ فِي بَيَان.» …")
        self.audio.play_arabic("السَّلَامُ عَلَيْكُمْ! مَرْحَبًا بِكَ فِي بَيَان.")

    def _install_hf_local(self) -> None:
        if not self.chk_network.isChecked():
            QMessageBox.information(
                self,
                "Netzwerk-Option erforderlich",
                "Aktiviere bitte zuerst im Tab «ZIP-Update & Netzwerk» die Netzwerk-Option, damit das Hugging-Face-Modell einmalig heruntergeladen werden kann. Danach läuft es 100 % offline!",
            )
            return
        model_id = self._current_hf_model()
        self.btn_install_hf.setEnabled(False)
        self.lbl_voice_msg.setText(f"Starte Download für '{model_id}'… (einmalig, danach 100 % offline)")
        worker = _HfInstallWorker(model_id)
        worker.progress.connect(self.lbl_voice_msg.setText)
        worker.done.connect(self._on_hf_install_done)
        self._install_worker = worker
        worker.start()

    def _on_hf_install_done(self, ok: bool, msg: str) -> None:
        self.btn_install_hf.setEnabled(True)
        self.lbl_voice_msg.setText(msg)
        self._refresh_diagnostics()

    def _clear_cache(self) -> None:
        n = self.audio.clear_tts_cache()
        self.lbl_voice_msg.setText(f"{n} gecachte Audiodateien gelöscht.")
        self._refresh_diagnostics()

    def _update_net_controls(self, enabled: bool) -> None:
        self.inp_zip_url.setEnabled(enabled)
        self.btn_zip_url.setEnabled(enabled)

    def _refresh_backups(self) -> None:
        self.list_backups.clear()
        for b in list_backups():
            kb = b.get("size_bytes", 0) / 1024.0
            self.list_backups.addItem(f"{b['filename']}  ({kb:.1f} KB)")

    def _install_local_zip(self) -> None:
        fp, _ = QFileDialog.getOpenFileName(
            self, "Bayan Update-ZIP auswählen", str(Path.home()), "ZIP-Archive (*.zip)"
        )
        if not fp:
            return
        try:
            res = apply_zip_update(Path(fp))
            self._refresh_backups()
            self.lbl_zip_status.setText(
                f"✓ Update auf v{res['new_version']} erfolgreich! ({res['updated_files_count']} Dateien, Backup: {res.get('backup_file')})"
            )
            self.zip_updated.emit()
            QMessageBox.information(
                self,
                "ZIP-Update erfolgreich",
                f"Bayan wurde erfolgreich auf v{res['new_version']} aktualisiert!\n"
                f"Backup gespeichert unter: {res.get('backup_file')}\n"
                "Lernfortschritt, Einstellungen und Audio-Cache blieben erhalten.",
            )
        except Exception as exc:
            self.lbl_zip_status.setText(f"✗ Fehler beim ZIP-Update: {exc}")
            QMessageBox.warning(self, "ZIP-Update fehlgeschlagen", str(exc))

    def _install_zip_from_url(self) -> None:
        url = self.inp_zip_url.text().strip()
        if not url:
            return
        try:
            res = fetch_and_apply_zip_url(url)
            self._refresh_backups()
            self.lbl_zip_status.setText(f"✓ Online-ZIP-Update auf v{res['new_version']} erfolgreich!")
            self.zip_updated.emit()
            QMessageBox.information(
                self, "Update erfolgreich", f"Aktualisiert auf v{res['new_version']} (Backup: {res.get('backup_file')})."
            )
        except Exception as exc:
            self.lbl_zip_status.setText(f"✗ URL-Update fehlgeschlagen: {exc}")
            QMessageBox.warning(self, "URL-Update fehlgeschlagen", str(exc))

    def _export_release_zip(self) -> None:
        default_name = str(Path.home() / f"bayan-arabic-v{get_version()}.zip")
        fp, _ = QFileDialog.getSaveFileName(self, "Release-ZIP speichern", default_name, "ZIP-Archiv (*.zip)")
        if not fp:
            return
        try:
            info = build_release_zip(output_path=Path(fp))
            self.lbl_zip_status.setText(
                f"✓ Release-ZIP erstellt: {info['path']} ({info['files_count']} Dateien, {info['size_bytes'] / 1024:.1f} KB)"
            )
        except Exception as exc:
            QMessageBox.warning(self, "Export fehlgeschlagen", str(exc))

    def _rollback_selected(self) -> None:
        item = self.list_backups.currentItem()
        if not item:
            return
        fname = item.text().split("  (")[0].strip()
        try:
            res = rollback_to_backup(fname)
            self.lbl_zip_status.setText(f"✓ Backup '{fname}' wiederhergestellt (v{res['new_version']}).")
            self.zip_updated.emit()
        except Exception as exc:
            QMessageBox.warning(self, "Rollback fehlgeschlagen", str(exc))
