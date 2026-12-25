"""
Offline-First Qt6 Audio Playback, Local Arabic TTS (espeak-ng), and Microphone Recorder.
Network TTS (gTTS) is strictly optional and only used when explicitly enabled by the user.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import tempfile
from pathlib import Path

from PySide6.QtCore import QObject, QUrl, Signal
from PySide6.QtMultimedia import (
    QAudioInput,
    QAudioOutput,
    QMediaCaptureSession,
    QMediaPlayer,
    QMediaRecorder,
)

from qt_app.i18n import resolve_media_path

CACHE_DIR = Path(tempfile.gettempdir()) / "bayan_qt_audio_cache"


class OfflineAudioEngine(QObject):
    """Handles local audio files, offline Arabic TTS via espeak-ng, and offline mic recording."""

    status_changed = Signal(str)
    recording_finished = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        self.slow_mode: bool = False
        self.network_enabled: bool = False
        self.espeak_bin: str | None = shutil.which("espeak-ng") or shutil.which("espeak")

        # QtMultimedia playback
        self.audio_output = QAudioOutput(self)
        self.audio_output.setVolume(0.95)
        self.player = QMediaPlayer(self)
        self.player.setAudioOutput(self.audio_output)

        # QtMultimedia microphone recording (100% offline)
        self.capture_session = QMediaCaptureSession(self)
        self.audio_input: QAudioInput | None = None
        self.recorder = QMediaRecorder(self)
        self.capture_session.setRecorder(self.recorder)
        self.is_recording: bool = False
        self.last_recording_path: Path | None = None

    def play_file(self, path: Path, *, slow: bool | None = None) -> None:
        use_slow = self.slow_mode if slow is None else slow
        self.player.stop()
        self.player.setSource(QUrl.fromLocalFile(str(path.resolve())))
        self.player.setPlaybackRate(0.68 if use_slow else 1.0)
        self.player.play()

    def play_arabic(self, text: str, audio_url: str = "", *, slow: bool | None = None) -> None:
        """Play custom saved audio file if present, otherwise synthesize offline Arabic audio."""
        use_slow = self.slow_mode if slow is None else slow
        local_audio = resolve_media_path(audio_url)
        if local_audio and local_audio.exists():
            self.play_file(local_audio, slow=use_slow)
            self.status_changed.emit(f"Audio: {local_audio.name}")
            return

        # Offline Arabic synthesis via espeak-ng
        if self.espeak_bin:
            speed = "105" if use_slow else "145"
            key = hashlib.sha1(f"{text}_{speed}".encode("utf-8")).hexdigest()[:12]
            wav_path = CACHE_DIR / f"ar_{key}.wav"
            if not wav_path.exists():
                try:
                    subprocess.run(
                        [self.espeak_bin, "-v", "ar", "-s", speed, "-w", str(wav_path), text],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        timeout=8,
                    )
                except Exception as exc:
                    self.status_changed.emit(f"Offline-TTS Fehler: {exc}")
                    return
            self.play_file(wav_path, slow=False)
            self.status_changed.emit("Offline Arabisch TTS (espeak-ng)")
            return

        # Optional Online TTS fallback ONLY when network mode is explicitly turned ON
        if self.network_enabled:
            try:
                from gtts import gTTS  # type: ignore

                key = hashlib.sha1(f"gtts_{text}_{use_slow}".encode("utf-8")).hexdigest()[:12]
                mp3_path = CACHE_DIR / f"gtts_{key}.mp3"
                if not mp3_path.exists():
                    gTTS(text=text, lang="ar", slow=use_slow).save(str(mp3_path))
                self.play_file(mp3_path, slow=False)
                self.status_changed.emit("Optional Online TTS (gTTS)")
                return
            except Exception as exc:
                self.status_changed.emit(f"Online-TTS nicht verfügbar: {exc}")
                return

        self.status_changed.emit(
            "Kein Offline-TTS gefunden (espeak-ng). Lade eigene Audiodateien in Tab 5 oder installiere espeak-ng."
        )

    def toggle_recording(self, target_path: Path | None = None) -> bool:
        """Start or stop offline microphone recording. Returns True if now recording."""
        if self.is_recording:
            self.recorder.stop()
            self.is_recording = False
            if self.last_recording_path:
                self.recording_finished.emit(str(self.last_recording_path))
            return False

        try:
            if self.audio_input is None:
                self.audio_input = QAudioInput(self)
                self.capture_session.setAudioInput(self.audio_input)
            out_path = target_path or (CACHE_DIR / "user_practice_recording.m4a")
            out_path.parent.mkdir(parents=True, exist_ok=True)
            self.last_recording_path = out_path
            self.recorder.setOutputLocation(QUrl.fromLocalFile(str(out_path.resolve())))
            self.recorder.record()
            self.is_recording = True
            self.status_changed.emit("Aufnahme läuft (100 % offline)…")
            return True
        except Exception as exc:
            self.is_recording = False
            self.status_changed.emit(f"Mikrofon nicht verfügbar: {exc}")
            return False

    def play_last_recording(self) -> None:
        if self.last_recording_path and self.last_recording_path.exists():
            self.play_file(self.last_recording_path, slow=False)
