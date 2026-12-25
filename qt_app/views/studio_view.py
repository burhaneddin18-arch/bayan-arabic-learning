"""View 5: Offline-First Template, Local Media Loader, Offline ZIP Updater/Rollback & Optional Network Box."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.media_service import AUDIO_DIR, IMAGES_DIR, ensure_dirs, fetch_remote_media, safe_stem
from app.models import WordCreateRequest
from app.updater import (
    apply_zip_update,
    build_release_zip,
    fetch_and_apply_zip_url,
    get_version,
    list_backups,
    rollback_to_backup,
)
from qt_app.i18n import ROOT, tr
from qt_app.widgets import MediaImageWidget


class StudioView(QScrollArea):
    """Module 5: Local media import, new words, offline ZIP update & rollback, plus optional network tools."""

    template_updated = Signal()

    def __init__(self, store, audio, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"
        self.network_enabled = False
        self.web_server_proc: subprocess.Popen | None = None

        self.setWidgetResizable(True)
        root = QWidget()
        self.setWidget(root)
        lay = QVBoxLayout(root)
        lay.setContentsMargins(18, 16, 18, 24)
        lay.setSpacing(14)

        # Header
        head = QHBoxLayout()
        self.lbl_title = QLabel()
        self.lbl_title.setProperty("class", "h1")
        self.btn_export_json = QPushButton()
        self.btn_export_json.setProperty("class", "secondaryBtn")
        self.btn_export_json.clicked.connect(self._export_json)
        self.btn_import_json = QPushButton()
        self.btn_import_json.setProperty("class", "primaryBtn")
        self.btn_import_json.clicked.connect(self._import_json)
        head.addWidget(self.lbl_title, 1)
        head.addWidget(self.btn_export_json)
        head.addWidget(self.btn_import_json)
        lay.addLayout(head)

        # Row 1: Local Media Loader + Add New Word
        row1 = QHBoxLayout()
        row1.setSpacing(14)
        lay.addLayout(row1)

        # Left Card: Offline Media Loader
        media_card = QFrame()
        media_card.setProperty("class", "card")
        mlay = QVBoxLayout(media_card)
        mlay.setContentsMargins(16, 14, 16, 14)
        mlay.setSpacing(10)

        self.lbl_media_box = QLabel()
        self.lbl_media_box.setProperty("class", "h2")
        mlay.addWidget(self.lbl_media_box)

        sel_row = QHBoxLayout()
        self.cmb_letter = QComboBox()
        self.cmb_word = QComboBox()
        self.cmb_letter.currentIndexChanged.connect(self._populate_words)
        self.cmb_word.currentIndexChanged.connect(self._render_preview)
        sel_row.addWidget(self.cmb_letter, 1)
        sel_row.addWidget(self.cmb_word, 2)
        mlay.addLayout(sel_row)

        prev_box = QFrame()
        prev_box.setProperty("class", "softBox")
        play = QHBoxLayout(prev_box)
        play.setContentsMargins(10, 10, 10, 10)
        self.prev_img = MediaImageWidget(radius=10)
        self.prev_img.setFixedSize(112, 84)
        pmeta = QVBoxLayout()
        self.lbl_prev_ar = QLabel()
        self.lbl_prev_ar.setStyleSheet("font-family: Amiri, serif; font-size: 24px; font-weight: 700;")
        self.lbl_prev_de = QLabel()
        self.lbl_prev_de.setProperty("class", "muted")
        self.lbl_prev_audio = QLabel()
        self.lbl_prev_audio.setProperty("class", "badgeTeal")
        pmeta.addWidget(self.lbl_prev_ar)
        pmeta.addWidget(self.lbl_prev_de)
        pmeta.addWidget(self.lbl_prev_audio, alignment=Qt.AlignmentFlag.AlignLeft)
        play.addWidget(self.prev_img)
        play.addLayout(pmeta, 1)
        mlay.addWidget(prev_box)

        self.cmb_audio_target = QComboBox()
        self.cmb_audio_target.addItem("Wort-Aussprache", "word")
        self.cmb_audio_target.addItem("Aussage / Beispielsatz", "statement")
        mlay.addWidget(self.cmb_audio_target)

        local_btns = QHBoxLayout()
        self.btn_pick_img = QPushButton()
        self.btn_pick_img.setProperty("class", "primaryBtn")
        self.btn_pick_img.clicked.connect(self._pick_local_image)
        self.btn_pick_audio = QPushButton()
        self.btn_pick_audio.setProperty("class", "tealBtn")
        self.btn_pick_audio.clicked.connect(self._pick_local_audio)
        self.btn_rec_audio = QPushButton()
        self.btn_rec_audio.setProperty("class", "blueBtn")
        self.btn_rec_audio.clicked.connect(self._toggle_record_into_template)
        local_btns.addWidget(self.btn_pick_img)
        local_btns.addWidget(self.btn_pick_audio)
        local_btns.addWidget(self.btn_rec_audio)
        mlay.addLayout(local_btns)

        self.lbl_media_status = QLabel("")
        self.lbl_media_status.setStyleSheet("color: #0F766E; font-weight: 600;")
        mlay.addWidget(self.lbl_media_status)
        mlay.addStretch()
        row1.addWidget(media_card, 1)

        # Right Card: Add New Word
        add_card = QFrame()
        add_card.setProperty("class", "card")
        alay = QVBoxLayout(add_card)
        alay.setContentsMargins(16, 14, 16, 14)
        alay.setSpacing(8)
        self.lbl_add_box = QLabel()
        self.lbl_add_box.setProperty("class", "h2")
        alay.addWidget(self.lbl_add_box)

        r_lp = QHBoxLayout()
        self.cmb_new_letter = QComboBox()
        self.cmb_new_pos = QComboBox()
        self.cmb_new_pos.addItem("Am Anfang", "initial")
        self.cmb_new_pos.addItem("In der Mitte", "medial")
        self.cmb_new_pos.addItem("Am Ende", "final")
        self.cmb_new_vowel = QComboBox()
        self.cmb_new_vowel.addItem("Kurzvokal", "kurz")
        self.cmb_new_vowel.addItem("Langvokal", "lang")
        r_lp.addWidget(self.cmb_new_letter)
        r_lp.addWidget(self.cmb_new_pos)
        r_lp.addWidget(self.cmb_new_vowel)
        alay.addLayout(r_lp)

        self.inp_ar = QLineEdit()
        self.inp_ar.setPlaceholderText("Arabisches Wort (z. B. بُسْتَان)")
        self.inp_latin = QLineEdit()
        self.inp_latin.setPlaceholderText("Lautschrift (z. B. bustān)")
        self.inp_de = QLineEdit()
        self.inp_de.setPlaceholderText("Bedeutung (z. B. Obstgarten)")
        self.inp_stmt_ar = QLineEdit()
        self.inp_stmt_ar.setPlaceholderText("Aussage auf Arabisch (z. B. البُسْتَانُ جَمِيلٌ.)")
        self.inp_stmt_de = QLineEdit()
        self.inp_stmt_de.setPlaceholderText("Aussage auf Deutsch (z. B. Der Obstgarten ist schön.)")
        for inp in (self.inp_ar, self.inp_latin, self.inp_de, self.inp_stmt_ar, self.inp_stmt_de):
            alay.addWidget(inp)

        self.btn_save_word = QPushButton()
        self.btn_save_word.setProperty("class", "primaryBtn")
        self.btn_save_word.clicked.connect(self._save_new_word)
        alay.addWidget(self.btn_save_word)
        row1.addWidget(add_card, 1)

        # Row 2: Offline ZIP Updater & Backups + Optional Network Box
        row2 = QHBoxLayout()
        row2.setSpacing(14)
        lay.addLayout(row2)

        # Offline ZIP Update & Rollback Card
        zip_card = QFrame()
        zip_card.setProperty("class", "card")
        zlay = QVBoxLayout(zip_card)
        zlay.setContentsMargins(16, 14, 16, 14)
        zlay.setSpacing(10)

        zhead = QHBoxLayout()
        self.lbl_zip_box = QLabel()
        self.lbl_zip_box.setProperty("class", "h2")
        self.lbl_ver_badge = QLabel(f"v{get_version()}")
        self.lbl_ver_badge.setProperty("class", "badgeCedar")
        zhead.addWidget(self.lbl_zip_box, 1)
        zhead.addWidget(self.lbl_ver_badge)
        zlay.addLayout(zhead)

        zbtns = QHBoxLayout()
        self.btn_local_zip = QPushButton()
        self.btn_local_zip.setProperty("class", "primaryBtn")
        self.btn_local_zip.clicked.connect(self._install_local_zip)
        self.btn_export_zip = QPushButton()
        self.btn_export_zip.setProperty("class", "secondaryBtn")
        self.btn_export_zip.clicked.connect(self._export_release_zip)
        zbtns.addWidget(self.btn_local_zip)
        zbtns.addWidget(self.btn_export_zip)
        zlay.addLayout(zbtns)

        self.lbl_zip_status = QLabel("")
        self.lbl_zip_status.setWordWrap(True)
        self.lbl_zip_status.setStyleSheet("color: #0F766E; font-weight: 600;")
        zlay.addWidget(self.lbl_zip_status)

        self.backups_box = QVBoxLayout()
        self.backups_box.setSpacing(6)
        zlay.addLayout(self.backups_box)
        zlay.addStretch()
        row2.addWidget(zip_card, 1)

        # Optional Network Features Card (DISABLED by default!)
        net_card = QFrame()
        net_card.setProperty("class", "card")
        nlay = QVBoxLayout(net_card)
        nlay.setContentsMargins(16, 14, 16, 14)
        nlay.setSpacing(9)

        self.lbl_net_box = QLabel()
        self.lbl_net_box.setProperty("class", "h2")
        self.lbl_net_hint = QLabel()
        self.lbl_net_hint.setProperty("class", "muted")
        self.lbl_net_hint.setWordWrap(True)
        nlay.addWidget(self.lbl_net_box)
        nlay.addWidget(self.lbl_net_hint)

        r_u1 = QHBoxLayout()
        self.inp_img_url = QLineEdit()
        self.inp_img_url.setPlaceholderText("https://example.com/bild.jpg")
        self.btn_img_url = QPushButton()
        self.btn_img_url.setProperty("class", "secondaryBtn")
        self.btn_img_url.clicked.connect(lambda: self._fetch_url("image"))
        r_u1.addWidget(self.inp_img_url, 1)
        r_u1.addWidget(self.btn_img_url)
        nlay.addLayout(r_u1)

        r_u2 = QHBoxLayout()
        self.inp_audio_url = QLineEdit()
        self.inp_audio_url.setPlaceholderText("https://example.com/audio.mp3")
        self.btn_audio_url = QPushButton()
        self.btn_audio_url.setProperty("class", "secondaryBtn")
        self.btn_audio_url.clicked.connect(lambda: self._fetch_url("audio"))
        r_u2.addWidget(self.inp_audio_url, 1)
        r_u2.addWidget(self.btn_audio_url)
        nlay.addLayout(r_u2)

        r_u3 = QHBoxLayout()
        self.inp_zip_url = QLineEdit()
        self.inp_zip_url.setPlaceholderText("https://example.com/bayan-arabic-v3.1.0.zip")
        self.btn_zip_url = QPushButton()
        self.btn_zip_url.setProperty("class", "tealBtn")
        self.btn_zip_url.clicked.connect(self._update_from_zip_url)
        r_u3.addWidget(self.inp_zip_url, 1)
        r_u3.addWidget(self.btn_zip_url)
        nlay.addLayout(r_u3)

        self.btn_web_server = QPushButton()
        self.btn_web_server.setProperty("class", "secondaryBtn")
        self.btn_web_server.clicked.connect(self._toggle_optional_web_server)
        nlay.addWidget(self.btn_web_server)
        nlay.addStretch()
        row2.addWidget(net_card, 1)

        self.refresh()

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.refresh()

    def set_network_enabled(self, enabled: bool) -> None:
        self.network_enabled = enabled
        for w in (
            self.inp_img_url,
            self.btn_img_url,
            self.inp_audio_url,
            self.btn_audio_url,
            self.inp_zip_url,
            self.btn_zip_url,
            self.btn_web_server,
        ):
            w.setEnabled(enabled)
        self.lbl_net_hint.setVisible(not enabled)
        if not enabled and self.web_server_proc:
            self._stop_web_server()

    def refresh(self) -> None:
        self.lbl_title.setText(tr(self.lang, "studioTitle"))
        self.btn_export_json.setText(tr(self.lang, "exportJson"))
        self.btn_import_json.setText(tr(self.lang, "importJson"))
        self.lbl_media_box.setText(tr(self.lang, "studioMediaBox"))
        self.btn_pick_img.setText(tr(self.lang, "pickImg"))
        self.btn_pick_audio.setText(tr(self.lang, "pickAudio"))
        self.btn_rec_audio.setText(tr(self.lang, "recSaveAudio"))
        self.lbl_add_box.setText(tr(self.lang, "addWordBox"))
        self.btn_save_word.setText(tr(self.lang, "saveWord"))
        self.lbl_zip_box.setText(tr(self.lang, "zipBox"))
        self.lbl_ver_badge.setText(f"v{get_version()} · Python {sys.version.split()[0]}")
        self.btn_local_zip.setText(tr(self.lang, "installLocalZip"))
        self.btn_export_zip.setText(tr(self.lang, "exportReleaseZip"))
        self.lbl_net_box.setText(tr(self.lang, "netBox"))
        self.lbl_net_hint.setText(tr(self.lang, "netDisabledHint"))
        self.btn_img_url.setText(tr(self.lang, "fetchImgUrl"))
        self.btn_audio_url.setText(tr(self.lang, "fetchAudioUrl"))
        self.btn_zip_url.setText(tr(self.lang, "updateZipUrl"))
        self.btn_web_server.setText(
            tr(self.lang, "stopWebBtn" if self.web_server_proc else "startWebBtn")
        )

        self._populate_letters()
        self._render_backups()
        self.set_network_enabled(self.network_enabled)

    def _populate_letters(self) -> None:
        is_ar = self.lang == "ar"
        cur_l = self.cmb_letter.currentData()
        for cmb in (self.cmb_letter, self.cmb_new_letter):
            cmb.blockSignals(True)
            cmb.clear()
            for l in self.store.get_template().get("letters", []):
                cmb.addItem(f"{l['letter']} · {l['name_ar'] if is_ar else l['name_de']}", l["id"])
            if cur_l:
                idx = cmb.findData(cur_l)
                if idx >= 0:
                    cmb.setCurrentIndex(idx)
            cmb.blockSignals(False)
        self._populate_words()

    def _populate_words(self) -> None:
        lid = self.cmb_letter.currentData()
        l = self.store.find_letter(lid) if lid else None
        self.cmb_word.blockSignals(True)
        self.cmb_word.clear()
        if l:
            is_ar = self.lang == "ar"
            for w in l.get("words", []):
                self.cmb_word.addItem(
                    f"{w['ar']} · {w['position_label_ar'] if is_ar else w['de']}",
                    w["id"],
                )
        self.cmb_word.blockSignals(False)
        self._render_preview()

    def _render_preview(self) -> None:
        lid = self.cmb_letter.currentData()
        wid = self.cmb_word.currentData()
        _, w = self.store.find_word(lid or "", wid or "")
        if not w:
            return
        self.prev_img.set_media(w["image_url"])
        self.lbl_prev_ar.setText(w["ar"])
        self.lbl_prev_de.setText(f"{w.get('latin', '')} · {w.get('de', '')} ({w.get('position_label_de', '')})")
        self.lbl_prev_audio.setText(
            f"Wort-Audio: {'Gespeichert ✓' if w.get('audio_url') else 'Offline TTS'}"
        )

    def _pick_local_image(self) -> None:
        lid = self.cmb_letter.currentData()
        wid = self.cmb_word.currentData()
        if not lid or not wid:
            return
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Bild auswählen", "", "Bilder (*.png *.jpg *.jpeg *.webp *.svg)"
        )
        if not file_path:
            return
        ensure_dirs()
        src = Path(file_path)
        data = src.read_bytes()
        digest = hashlib.sha1(data).hexdigest()[:8]
        dst_name = f"{safe_stem(f'{lid}_{wid}')}_{digest}{src.suffix.lower()}"
        shutil.copy2(src, IMAGES_DIR / dst_name)
        self.store.update_word_media(lid, wid, image_url=f"/static/media/images/{dst_name}")
        self.lbl_media_status.setText(f"✓ Bild lokal gespeichert: {dst_name}")
        self._render_preview()
        self.template_updated.emit()

    def _pick_local_audio(self) -> None:
        lid = self.cmb_letter.currentData()
        wid = self.cmb_word.currentData()
        if not lid or not wid:
            return
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Audiodatei auswählen", "", "Audio (*.mp3 *.wav *.ogg *.m4a *.webm)"
        )
        if not file_path:
            return
        ensure_dirs()
        src = Path(file_path)
        target = self.cmb_audio_target.currentData()
        data = src.read_bytes()
        digest = hashlib.sha1(data).hexdigest()[:8]
        dst_name = f"{safe_stem(f'{lid}_{wid}_{target}')}_{digest}{src.suffix.lower()}"
        shutil.copy2(src, AUDIO_DIR / dst_name)
        url = f"/static/media/audio/{dst_name}"
        if target == "statement":
            self.store.update_word_media(lid, wid, statement_audio_url=url)
        else:
            self.store.update_word_media(lid, wid, audio_url=url)
        self.lbl_media_status.setText(f"✓ Audio lokal gespeichert: {dst_name}")
        self._render_preview()
        self.template_updated.emit()

    def _toggle_record_into_template(self) -> None:
        lid = self.cmb_letter.currentData()
        wid = self.cmb_word.currentData()
        target = self.cmb_audio_target.currentData()
        if not lid or not wid:
            return
        ensure_dirs()
        dst_name = f"rec_{safe_stem(f'{lid}_{wid}_{target}')}.m4a"
        dst_path = AUDIO_DIR / dst_name
        now_rec = self.audio.toggle_recording(target_path=dst_path)
        self.btn_rec_audio.setProperty("recording", "true" if now_rec else "false")
        self.btn_rec_audio.style().unpolish(self.btn_rec_audio)
        self.btn_rec_audio.style().polish(self.btn_rec_audio)
        if not now_rec:
            url = f"/static/media/audio/{dst_name}"
            if target == "statement":
                self.store.update_word_media(lid, wid, statement_audio_url=url)
            else:
                self.store.update_word_media(lid, wid, audio_url=url)
            self.lbl_media_status.setText(f"✓ Aufnahme ins Template gespeichert: {dst_name}")
            self._render_preview()
            self.template_updated.emit()
        else:
            self.lbl_media_status.setText("Aufnahme läuft… erneut klicken zum Speichern.")

    def _save_new_word(self) -> None:
        if not self.inp_ar.text().strip() or not self.inp_stmt_ar.text().strip():
            QMessageBox.warning(self, "Bayan", "Bitte arabisches Wort und Aussage ausfüllen.")
            return
        lid = self.cmb_new_letter.currentData()
        req = WordCreateRequest(
            position=self.cmb_new_pos.currentData(),
            vowel_type=self.cmb_new_vowel.currentData(),
            ar=self.inp_ar.text().strip(),
            latin=self.inp_latin.text().strip(),
            de=self.inp_de.text().strip() or self.inp_ar.text().strip(),
            statement_ar=self.inp_stmt_ar.text().strip(),
            statement_de=self.inp_stmt_de.text().strip(),
        )
        self.store.add_word(lid, req)
        for inp in (self.inp_ar, self.inp_latin, self.inp_de, self.inp_stmt_ar, self.inp_stmt_de):
            inp.clear()
        self.lbl_media_status.setText("✓ Neues Wort im Template gespeichert!")
        self.refresh()
        self.template_updated.emit()

    def _install_local_zip(self) -> None:
        zip_path, _ = QFileDialog.getOpenFileName(self, "Update-ZIP wählen", "", "ZIP-Archive (*.zip)")
        if not zip_path:
            return
        try:
            res = apply_zip_update(Path(zip_path))
            self.store.reload()
            self.lbl_zip_status.setText(
                f"✓ Update v{res['old_version']} → v{res['new_version']} ({res['updated_files_count']} Dateien · Backup: {res['backup_file']})"
            )
            self.refresh()
            self.template_updated.emit()
        except Exception as exc:
            QMessageBox.critical(self, "ZIP-Update Fehler", str(exc))

    def _export_release_zip(self) -> None:
        default_name = f"bayan-arabic-v{get_version()}.zip"
        out_path, _ = QFileDialog.getSaveFileName(self, "Release-ZIP speichern", default_name, "ZIP-Archive (*.zip)")
        if not out_path:
            return
        info = build_release_zip(output_path=Path(out_path))
        self.lbl_zip_status.setText(f"✓ Release-ZIP erstellt ({info['files_count']} Dateien): {info['filename']}")

    def _export_json(self) -> None:
        out_path, _ = QFileDialog.getSaveFileName(self, "Template JSON exportieren", "arabic_level1_template.json", "JSON (*.json)")
        if not out_path:
            return
        Path(out_path).write_text(json.dumps(self.store.get_template(), ensure_ascii=False, indent=2), encoding="utf-8")
        self.lbl_media_status.setText("✓ Template JSON exportiert.")

    def _import_json(self) -> None:
        in_path, _ = QFileDialog.getOpenFileName(self, "Template JSON importieren", "", "JSON (*.json)")
        if not in_path:
            return
        try:
            payload = json.loads(Path(in_path).read_text(encoding="utf-8"))
            self.store.import_template(payload)
            self.refresh()
            self.template_updated.emit()
            self.lbl_media_status.setText("✓ Template JSON importiert.")
        except Exception as exc:
            QMessageBox.critical(self, "Import-Fehler", str(exc))

    def _render_backups(self) -> None:
        while self.backups_box.count():
            item = self.backups_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        backups = list_backups()[:4]
        if not backups:
            lbl = QLabel("Noch keine Backups — werden vor jedem ZIP-Update automatisch angelegt.")
            lbl.setProperty("class", "muted")
            self.backups_box.addWidget(lbl)
            return
        for b in backups:
            row_f = QFrame()
            row_f.setProperty("class", "softBox")
            rl = QHBoxLayout(row_f)
            rl.setContentsMargins(10, 6, 10, 6)
            lbl = QLabel(f"{b['filename']}  (v{b['version'] or '?'})")
            lbl.setStyleSheet("font-size: 11px; font-weight: 600;")
            btn = QPushButton(tr(self.lang, "rollback"))
            btn.setProperty("class", "secondaryBtn")
            fname = b["filename"]
            btn.clicked.connect(lambda _=False, f=fname: self._do_rollback(f))
            rl.addWidget(lbl, 1)
            rl.addWidget(btn)
            self.backups_box.addWidget(row_f)

    def _do_rollback(self, filename: str) -> None:
        try:
            res = rollback_to_backup(filename)
            self.store.reload()
            self.lbl_zip_status.setText(f"✓ Rollback auf v{res['new_version']} ({filename}) abgeschlossen.")
            self.refresh()
            self.template_updated.emit()
        except Exception as exc:
            QMessageBox.critical(self, "Rollback-Fehler", str(exc))

    # Optional Network Handlers
    def _fetch_url(self, kind: str) -> None:
        if not self.network_enabled:
            return
        lid = self.cmb_letter.currentData()
        wid = self.cmb_word.currentData()
        url = self.inp_img_url.text().strip() if kind == "image" else self.inp_audio_url.text().strip()
        if not url or not lid or not wid:
            return
        try:
            mtype = "image" if kind == "image" else ("statement_audio" if self.cmb_audio_target.currentData() == "statement" else "audio")
            local_url = fetch_remote_media(url, mtype, f"{lid}_{wid}_{mtype}")
            if mtype == "image":
                self.store.update_word_media(lid, wid, image_url=local_url)
                self.inp_img_url.clear()
            elif mtype == "statement_audio":
                self.store.update_word_media(lid, wid, statement_audio_url=local_url)
                self.inp_audio_url.clear()
            else:
                self.store.update_word_media(lid, wid, audio_url=local_url)
                self.inp_audio_url.clear()
            self.lbl_media_status.setText(f"✓ Von URL geladen: {local_url}")
            self._render_preview()
            self.template_updated.emit()
        except Exception as exc:
            QMessageBox.warning(self, "URL-Download", str(exc))

    def _update_from_zip_url(self) -> None:
        if not self.network_enabled:
            return
        url = self.inp_zip_url.text().strip()
        if not url:
            return
        try:
            res = fetch_and_apply_zip_url(url)
            self.store.reload()
            self.inp_zip_url.clear()
            self.lbl_zip_status.setText(f"✓ Online-ZIP-Update v{res['old_version']} → v{res['new_version']} installiert!")
            self.refresh()
            self.template_updated.emit()
        except Exception as exc:
            QMessageBox.warning(self, "ZIP-URL Fehler", str(exc))

    def _toggle_optional_web_server(self) -> None:
        if self.web_server_proc:
            self._stop_web_server()
        else:
            try:
                self.web_server_proc = subprocess.Popen(
                    [sys.executable, str(ROOT / "run.py"), "--web"],
                    cwd=str(ROOT),
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self.btn_web_server.setText(tr(self.lang, "stopWebBtn"))
                self.lbl_zip_status.setText("Optionaler Web-Server läuft auf Port 8000.")
            except Exception as exc:
                QMessageBox.warning(self, "Web-Server", str(exc))

    def _stop_web_server(self) -> None:
        if self.web_server_proc:
            self.web_server_proc.terminate()
            self.web_server_proc = None
            self.btn_web_server.setText(tr(self.lang, "startWebBtn"))
            self.lbl_zip_status.setText("Optionaler Web-Server gestoppt (100 % Offline).")
