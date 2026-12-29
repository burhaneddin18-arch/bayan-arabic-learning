"""
Multi-Backend Offline-First & Hugging Face Neural Arabic Audio Engine for Bayan v5.0.0.

Supported Voice Engines (selectable in top Settings Menu):
  1. auto     : Local saved audio -> Permanent disk TTS cache -> HF Local (if installed)
                -> HF API (if network + token/requested) -> espeak-ng -> OS Native Speech -> gTTS
  2. hf_local : 100% Offline Hugging Face VITS Neural Arabic Voice (facebook/mms-tts-ara)
                via transformers + torch (cached locally after download)
  3. hf_api   : Hugging Face Inference API (facebook/mms-tts-ara / mms-tts-arb) via built-in
                urllib (zero extra pip packages) + permanent local cache for offline replay
  4. espeak   : Local espeak-ng / espeak Arabic synthesis (checks PATH + Windows/macOS install dirs)
  5. system   : OS native offline speech (Windows SAPI PowerShell / macOS 'say -v Majed' / Linux espeak-ng)
  6. gtts     : Optional Google TTS (when network is enabled & gTTS is installed)

All synthesis runs on a background QThread so comic animations and UI stay 100% fluid.
"""

from __future__ import annotations

import hashlib
import json
import platform
import shutil
import struct
import subprocess
import tempfile
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any

from PySide6.QtCore import QElapsedTimer, QObject, QThread, QTimer, QUrl, Signal
from PySide6.QtMultimedia import (
    QAudioInput,
    QAudioOutput,
    QMediaCaptureSession,
    QMediaPlayer,
    QMediaRecorder,
)

from app.learning import Timings
from app.settings_store import load_settings
from qt_app.i18n import resolve_media_path

ROOT = Path(__file__).resolve().parent.parent
BUNDLED_AUDIO_DIR = ROOT / "static" / "media" / "audio" / "bundled"
TTS_CACHE_DIR = ROOT / "app" / "data" / "tts_cache"
TEMP_DIR = Path(tempfile.gettempdir()) / "bayan_qt_audio_cache"

# Cache loaded local Hugging Face pipeline in-process so repeat calls are instant
_HF_LOCAL_CACHE: dict[str, tuple[Any, Any]] = {}


def bundled_audio_key(text: str) -> str:
    norm = " ".join((text or "").strip().split())
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:12]


def _mp3_kbits(head: bytes) -> int:
    """Bit rate from the first MP3 frame header (constant bit rate files)."""
    mpeg1 = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0)
    mpeg2 = (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0)
    for i in range(len(head) - 3):
        if head[i] == 0xFF and head[i + 1] & 0xE6 == 0xE2 and (head[i + 2] >> 2) & 3 != 3:
            table = mpeg1 if (head[i + 1] >> 3) & 3 == 3 else mpeg2
            if rate := table[head[i + 2] >> 4]:
                return rate
    return 24


def find_bundled_audio(text: str) -> Path | None:
    """Return pre-bundled 100% local MP3/WAV file for text if present in static/media/audio/bundled/."""
    if not BUNDLED_AUDIO_DIR.exists():
        return None
    key = bundled_audio_key(text)
    for ext in (".mp3", ".wav", ".ogg"):
        p = BUNDLED_AUDIO_DIR / f"ar_{key}{ext}"
        if p.exists() and p.stat().st_size > 150:
            return p
    return None


def find_espeak_binary() -> str | None:
    """Locate espeak-ng / espeak on PATH or standard Windows/macOS installation directories."""
    for name in ("espeak-ng", "espeak"):
        found = shutil.which(name)
        if found:
            return found
    sys_name = platform.system().lower()
    candidates: list[Path] = []
    if sys_name.startswith("win"):
        candidates = [
            Path(r"C:\Program Files\eSpeak NG\espeak-ng.exe"),
            Path(r"C:\Program Files (x86)\eSpeak NG\espeak-ng.exe"),
            Path(r"C:\Program Files\eSpeak\command_line\espeak.exe"),
        ]
    elif sys_name == "darwin":
        candidates = [
            Path("/opt/homebrew/bin/espeak-ng"),
            Path("/usr/local/bin/espeak-ng"),
            Path("/opt/homebrew/bin/espeak"),
        ]
    for c in candidates:
        if c.exists():
            return str(c)
    return None


def _detect_audio_ext(raw: bytes, content_type: str = "") -> str:
    if raw[:4] == b"RIFF":
        return ".wav"
    if raw[:4] == b"fLaC":
        return ".flac"
    if raw[:4] == b"OggS":
        return ".ogg"
    if raw[:3] == b"ID3" or (len(raw) > 2 and raw[0] == 0xFF and (raw[1] & 0xE0) == 0xE0):
        return ".mp3"
    ct = content_type.lower()
    if "flac" in ct:
        return ".flac"
    if "mpeg" in ct or "mp3" in ct:
        return ".mp3"
    if "ogg" in ct:
        return ".ogg"
    return ".wav"


def _write_pcm16_wav(path: Path, samples: list[float] | Any, sample_rate: int = 16000) -> None:
    """Write mono float audio waveform (-1..1) to standard 16-bit PCM WAV using stdlib wave."""
    # Support numpy/torch tensors or Python sequences cleanly without requiring scipy
    if hasattr(samples, "detach"):
        samples = samples.detach().cpu().numpy()
    if hasattr(samples, "squeeze"):
        samples = samples.squeeze()
    if hasattr(samples, "tolist"):
        samples = samples.tolist()
    pcm = bytearray()
    for s in samples:
        val = max(-1.0, min(1.0, float(s)))
        pcm.extend(struct.pack("<h", int(val * 32767.0)))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sample_rate))
        wf.writeframes(bytes(pcm))


def _synthesize_hf_local(text: str, model_id: str, out_wav: Path) -> Path:
    """Synthesize natural Arabic speech 100% locally via Hugging Face VITS (facebook/mms-tts-ara)."""
    import torch  # type: ignore
    from transformers import AutoTokenizer, VitsModel  # type: ignore

    if model_id not in _HF_LOCAL_CACHE:
        tok = AutoTokenizer.from_pretrained(model_id)
        mod = VitsModel.from_pretrained(model_id)
        mod.eval()
        _HF_LOCAL_CACHE[model_id] = (tok, mod)
    tok, mod = _HF_LOCAL_CACHE[model_id]

    inputs = tok(text, return_tensors="pt")
    with torch.no_grad():
        output = mod(**inputs).waveform
    sr = getattr(mod.config, "sampling_rate", 16000)
    _write_pcm16_wav(out_wav, output, sample_rate=sr)
    return out_wav


def _synthesize_hf_api(text: str, model_id: str, token: str, cache_stem: Path) -> Path:
    """Call Hugging Face Inference API for digital Arabic speech and cache permanently on disk."""
    endpoints = [
        f"https://router.huggingface.co/hf-inference/models/{model_id}",
        f"https://api-inference.huggingface.co/models/{model_id}",
    ]
    payload = json.dumps({"inputs": text}).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "audio/wav, audio/flac, audio/mpeg, */*",
        "User-Agent": "Bayan-Arabic-Learning/5.0.0",
    }
    if token.strip():
        headers["Authorization"] = f"Bearer {token.strip()}"

    last_err = "Unbekannter Fehler"
    for url in endpoints:
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=22) as resp:
                raw = resp.read()
                ctype = resp.headers.get("Content-Type", "")
                if not raw or len(raw) < 64:
                    last_err = "Leere Audio-Antwort von Hugging Face"
                    continue
                if "json" in ctype.lower():
                    msg = raw.decode("utf-8", errors="replace")[:180]
                    last_err = f"Hugging Face Antwort: {msg}"
                    continue
                ext = _detect_audio_ext(raw, ctype)
                out_path = cache_stem.with_suffix(ext)
                out_path.write_bytes(raw)
                return out_path
        except urllib.error.HTTPError as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", errors="replace")[:140]
            except Exception:
                pass
            if exc.code in (401, 403):
                raise RuntimeError(
                    "Hugging Face API benötigt ein kostenloses Access-Token (Einstellungen → Stimme & Hugging Face)."
                ) from exc
            if exc.code == 503:
                raise RuntimeError(
                    "Hugging Face Modell wird gerade gestartet (Warm-up) — bitte in 5 Sekunden erneut klicken."
                ) from exc
            last_err = f"HTTP {exc.code}: {body}"
        except Exception as exc:
            last_err = str(exc)

    raise RuntimeError(f"Hugging Face API fehlgeschlagen: {last_err}")


def _synthesize_espeak(text: str, espeak_bin: str, slow: bool, out_wav: Path) -> Path:
    speed = "105" if slow else "145"
    subprocess.run(
        [espeak_bin, "-v", "ar", "-s", speed, "-w", str(out_wav), text],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=10,
    )
    return out_wav


def _synthesize_os_native(text: str, slow: bool, out_wav: Path) -> Path:
    """Offline OS-native speech synthesis fallback for Windows (SAPI) and macOS (say)."""
    sys_name = platform.system().lower()
    if sys_name.startswith("win"):
        rate = -3 if slow else 0
        safe_txt = text.replace("'", "''")
        ps_script = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "$ar = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like 'ar*' } | Select-Object -First 1; "
            "if ($ar) { $s.SelectVoice($ar.VoiceInfo.Name) }; "
            f"$s.Rate = {rate}; "
            f"$s.SetOutputToWaveFile('{str(out_wav)}'); "
            f"$s.Speak('{safe_txt}'); "
            "$s.Dispose();"
        )
        subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_script],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=15,
        )
        if out_wav.exists() and out_wav.stat().st_size > 100:
            return out_wav
        raise RuntimeError("Windows SAPI erzeugte keine Audiodatei")

    if sys_name == "darwin":
        aiff_path = out_wav.with_suffix(".aiff")
        rate = "135" if slow else "175"
        for voice in ("Majed", "Maged", "Tarik", "Laila"):
            res = subprocess.run(
                ["say", "-v", voice, "-r", rate, "-o", str(aiff_path), text],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=12,
            )
            if res.returncode == 0 and aiff_path.exists() and aiff_path.stat().st_size > 100:
                return aiff_path
        raise RuntimeError("macOS 'say' fand keine arabische Stimme (Systemeinstellungen → Sprachausgabe → Majed)")

    raise RuntimeError("Keine native OS-Stimme auf diesem System gefunden")


def _synthesize_gtts(text: str, slow: bool, out_mp3: Path) -> Path:
    from gtts import gTTS  # type: ignore

    gTTS(text=text, lang="ar", slow=slow).save(str(out_mp3))
    return out_mp3


class _TtsWorker(QThread):
    """Non-blocking background worker for Hugging Face / Offline Arabic speech synthesis."""

    ready = Signal(str, str, float)  # file_path, status_message, playback_rate
    failed = Signal(str)

    def __init__(
        self,
        *,
        text: str,
        engine: str,
        hf_model: str,
        hf_token: str,
        network_enabled: bool,
        slow: bool,
        speech_rate: float,
        espeak_bin: str | None,
    ) -> None:
        super().__init__()
        self.text = text
        self.engine = engine
        self.hf_model = hf_model
        self.hf_token = hf_token
        self.network_enabled = network_enabled
        self.slow = slow
        self.speech_rate = speech_rate
        self.espeak_bin = espeak_bin

    def _find_cached_hf(self, cache_stem: Path) -> Path | None:
        for ext in (".wav", ".flac", ".mp3", ".ogg"):
            p = cache_stem.with_suffix(ext)
            if p.exists() and p.stat().st_size > 100:
                return p
        return None

    def run(self) -> None:
        TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        TEMP_DIR.mkdir(parents=True, exist_ok=True)
        effective_rate = 0.68 if self.slow else self.speech_rate
        text_hash = hashlib.sha1(f"{self.hf_model}|{self.text}".encode("utf-8")).hexdigest()[:14]
        hf_cache_stem = TTS_CACHE_DIR / f"hf_{text_hash}"

        # 1. Permanent Hugging Face disk cache hit -> instant 100% offline playback!
        if self.engine in ("auto", "hf_local", "hf_api"):
            cached = self._find_cached_hf(hf_cache_stem)
            if cached:
                self.ready.emit(str(cached), f"Hugging Face Stimme (Offline-Cache · {self.hf_model})", effective_rate)
                return

        errors: list[str] = []

        # Helper wrappers
        def try_hf_local() -> tuple[Path, str, float] | None:
            try:
                out = _synthesize_hf_local(self.text, self.hf_model, hf_cache_stem.with_suffix(".wav"))
                return out, f"Hugging Face Neural-Stimme lokal ({self.hf_model})", effective_rate
            except ImportError:
                errors.append("HF Lokal: 'transformers' & 'torch' nicht installiert")
                return None
            except Exception as exc:
                errors.append(f"HF Lokal: {exc}")
                return None

        def try_hf_api() -> tuple[Path, str, float] | None:
            if not self.network_enabled:
                errors.append("HF API: Netzwerk-Option ist deaktiviert (oben im Menü aktivieren)")
                return None
            try:
                out = _synthesize_hf_api(self.text, self.hf_model, self.hf_token, hf_cache_stem)
                return out, f"Hugging Face Neural-Stimme ({self.hf_model} · lokal gespeichert)", effective_rate
            except Exception as exc:
                errors.append(str(exc))
                return None

        def try_espeak() -> tuple[Path, str, float] | None:
            if not self.espeak_bin:
                errors.append("espeak-ng nicht gefunden")
                return None
            try:
                key = hashlib.sha1(f"esp|{self.slow}|{self.text}".encode("utf-8")).hexdigest()[:12]
                wav_p = TEMP_DIR / f"ar_{key}.wav"
                if not wav_p.exists():
                    _synthesize_espeak(self.text, self.espeak_bin, self.slow, wav_p)
                return wav_p, "Offline Arabisch TTS (espeak-ng)", 1.0 if self.slow else self.speech_rate
            except Exception as exc:
                errors.append(f"espeak-ng: {exc}")
                return None

        def try_system() -> tuple[Path, str, float] | None:
            try:
                key = hashlib.sha1(f"sys|{self.slow}|{self.text}".encode("utf-8")).hexdigest()[:12]
                wav_p = TEMP_DIR / f"sys_{key}.wav"
                out = _synthesize_os_native(self.text, self.slow, wav_p)
                return out, "Offline System-Stimme", 1.0
            except Exception as exc:
                errors.append(f"System-Stimme: {exc}")
                return None

        def try_gtts() -> tuple[Path, str, float] | None:
            if not self.network_enabled:
                errors.append("gTTS: Netzwerk-Option ist deaktiviert")
                return None
            try:
                key = hashlib.sha1(f"gtts|{self.slow}|{self.text}".encode("utf-8")).hexdigest()[:12]
                mp3_p = TTS_CACHE_DIR / f"gtts_{key}.mp3"
                if not mp3_p.exists():
                    _synthesize_gtts(self.text, self.slow, mp3_p)
                return mp3_p, "Online Arabisch TTS (gTTS · gecacht)", 1.0
            except Exception as exc:
                errors.append(f"gTTS: {exc}")
                return None

        order_map = {
            "hf_local": [try_hf_local, try_espeak, try_system],
            "hf_api": [try_hf_api, try_hf_local, try_espeak, try_system],
            "espeak": [try_espeak, try_system],
            "system": [try_system, try_espeak],
            "gtts": [try_gtts, try_hf_api, try_espeak],
            "auto": (
                [try_hf_local, try_hf_api, try_espeak, try_system, try_gtts]
                if (self.network_enabled and self.hf_token.strip())
                else [try_hf_local, try_espeak, try_system, try_hf_api, try_gtts]
            ),
        }

        for fn in order_map.get(self.engine, order_map["auto"]):
            res = fn()
            if res is not None:
                path, msg, rate = res
                self.ready.emit(str(path), msg, rate)
                return

        summary = " | ".join(errors[:3]) if errors else "Keine Sprachausgabe verfügbar"
        self.failed.emit(
            f"Aussprache konnte nicht erzeugt werden ({summary}). "
            "Öffne oben «Einstellungen → Stimme & Hugging Face», um Hugging Face TTS oder espeak-ng einzurichten."
        )


class OfflineAudioEngine(QObject):
    """Handles local audio files, Hugging Face neural Arabic voices, offline TTS, and mic recording."""

    status_changed = Signal(str)
    recording_finished = Signal(str)
    playback_error = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        TEMP_DIR.mkdir(parents=True, exist_ok=True)

        cfg = load_settings()
        self.voice_engine: str = str(cfg.get("voice_engine", "auto"))
        self.hf_model: str = str(cfg.get("hf_model", "facebook/mms-tts-ara"))
        self.hf_token: str = str(cfg.get("hf_token", ""))
        self.speech_rate: float = float(cfg.get("speech_rate", 1.0))
        self.volume: float = float(cfg.get("volume", 0.95))
        self.slow_mode: bool = False
        self.network_enabled: bool = bool(cfg.get("network_enabled", False))
        self.espeak_bin: str | None = find_espeak_binary()

        self._active_worker: _TtsWorker | None = None
        self._worker_busy: bool = False
        self._workers: set[_TtsWorker] = set()
        self._last_played_file: Path | None = None

        # Clock of the current utterance: drives word highlighting and chaining of sentences
        self.timings = Timings()
        self._clock = QElapsedTimer()
        self._clock_base: float = 0.0
        self._clock_last: int = -1
        self._length_ms: float = 0.0
        self._seek_to: int = 0
        self._segment_end: int = 0
        self._segment_timer = QTimer(self)
        self._segment_timer.setInterval(15)
        self._segment_timer.timeout.connect(self._check_segment_end)
        self._sequence: list[str] = []
        self._sequence_timer = QTimer(self)
        self._sequence_timer.setInterval(60)
        self._sequence_timer.timeout.connect(self._advance_sequence)

        # QtMultimedia playback
        self.audio_output = QAudioOutput(self)
        self.audio_output.setVolume(self.volume)
        self.player = QMediaPlayer(self)
        self.player.setAudioOutput(self.audio_output)
        self.player.errorOccurred.connect(self._on_media_error)
        self.player.mediaStatusChanged.connect(self._on_media_status)

        # QtMultimedia microphone recording (100% offline)
        self.capture_session = QMediaCaptureSession(self)
        self.audio_input: QAudioInput | None = None
        self.recorder = QMediaRecorder(self)
        self.capture_session.setRecorder(self.recorder)
        self.is_recording: bool = False
        self.last_recording_path: Path | None = None

    def apply_settings(self, cfg: dict[str, Any]) -> None:
        self.voice_engine = str(cfg.get("voice_engine", self.voice_engine))
        self.hf_model = str(cfg.get("hf_model", self.hf_model))
        self.hf_token = str(cfg.get("hf_token", self.hf_token))
        self.speech_rate = max(0.55, min(1.35, float(cfg.get("speech_rate", self.speech_rate))))
        self.volume = max(0.0, min(1.0, float(cfg.get("volume", self.volume))))
        self.network_enabled = bool(cfg.get("network_enabled", self.network_enabled))
        self.audio_output.setVolume(self.volume)

    def voice_diagnostics(self) -> dict[str, Any]:
        """Return availability of every voice backend for the Settings dialog."""
        has_hf_local = False
        try:
            import torch  # noqa: F401
            import transformers  # noqa: F401
            has_hf_local = True
        except ImportError:
            pass
        has_gtts = False
        try:
            import gtts  # noqa: F401
            has_gtts = True
        except ImportError:
            pass
        cached_files = list(TTS_CACHE_DIR.glob("*.*")) if TTS_CACHE_DIR.exists() else []
        cache_kb = sum(f.stat().st_size for f in cached_files) / 1024.0
        bundled_files = list(BUNDLED_AUDIO_DIR.glob("ar_*.*")) if BUNDLED_AUDIO_DIR.exists() else []
        bundled_mb = sum(f.stat().st_size for f in bundled_files) / (1024.0 * 1024.0)
        bundled_voice = "Menschliche Neural-Stimme (ar-SA-HamedNeural)"
        mpath = BUNDLED_AUDIO_DIR / "voice_manifest.json"
        if mpath.exists():
            try:
                bundled_voice = json.loads(mpath.read_text(encoding="utf-8")).get("voice_label_de", bundled_voice)
            except Exception:
                pass
        return {
            "bundled_count": len(bundled_files),
            "bundled_mb": round(bundled_mb, 2),
            "bundled_voice": bundled_voice,
            "espeak": bool(self.espeak_bin),
            "espeak_path": self.espeak_bin or "",
            "hf_local": has_hf_local,
            "hf_api_ready": bool(self.network_enabled),
            "hf_has_token": bool(self.hf_token.strip()),
            "os_native": platform.system().lower() in ("windows", "darwin"),
            "gtts": has_gtts,
            "cache_count": len(cached_files),
            "cache_kb": round(cache_kb, 1),
        }

    def clear_tts_cache(self) -> int:
        count = 0
        for folder in (TTS_CACHE_DIR, TEMP_DIR):
            if folder.exists():
                for f in folder.glob("*.*"):
                    try:
                        f.unlink()
                        count += 1
                    except Exception:
                        pass
        return count

    def _on_media_error(self, _error, error_string: str) -> None:
        """Fallback to OS native WAV/audio player if QtMultimedia backend has an audio device/codec error."""
        if self._last_played_file and self._last_played_file.exists():
            if self._fallback_os_play(self._last_played_file):
                return
        self.status_changed.emit(f"Audio-Wiedergabe Hinweis: {error_string}")

    def _fallback_os_play(self, path: Path) -> bool:
        sys_name = platform.system().lower()
        try:
            if sys_name.startswith("win") and path.suffix.lower() == ".wav":
                import winsound  # type: ignore

                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
                return True
            if sys_name == "darwin" and shutil.which("afplay"):
                subprocess.Popen(["afplay", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
            if sys_name == "linux":
                for player in ("paplay", "aplay", "ffplay"):
                    bin_p = shutil.which(player)
                    if bin_p:
                        cmd = [bin_p, "-nodisp", "-autoexit", str(path)] if player == "ffplay" else [bin_p, str(path)]
                        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        return True
        except Exception:
            return False
        return False

    def play_file(
        self,
        path: Path,
        *,
        slow: bool | None = None,
        rate: float | None = None,
        segment: tuple[int, int] | None = None,
    ) -> None:
        """Play a file, or with segment=(start, end) in ms only that part of it."""
        use_slow = self.slow_mode if slow is None else slow
        play_rate = rate if rate is not None else (0.68 if use_slow else self.speech_rate)
        self._last_played_file = path
        self._segment_timer.stop()
        self.player.stop()
        self._seek_to, self._segment_end = segment or (0, 0)
        self._length_ms = (segment[1] - segment[0]) if segment else self.file_length_ms(path)
        self._clock_base, self._clock_last = float(self._seek_to), -1
        self._clock.start()
        self.player.setSource(QUrl())  # the same file again must load again, otherwise no seek happens
        self.player.setSource(QUrl.fromLocalFile(str(path.resolve())))
        self.audio_output.setVolume(self.volume)
        self.player.setPlaybackRate(play_rate)
        self.player.play()
        if segment:
            self._segment_timer.start()

    def _on_media_status(self, status: QMediaPlayer.MediaStatus) -> None:
        loaded = (QMediaPlayer.MediaStatus.LoadedMedia, QMediaPlayer.MediaStatus.BufferedMedia)
        if status in loaded and self._seek_to:
            start, self._seek_to = self._seek_to, 0
            self.player.setPosition(start)

    def _check_segment_end(self) -> None:
        if not self.player.isPlaying() and self._clock.elapsed() > 1500:
            self._segment_timer.stop()
        elif not self._seek_to and self.player.position() > 0 and self.position_ms() >= self._segment_end:
            self._segment_timer.stop()
            self.player.stop()

    # ------------------------------------------------------------------ Clock of the current utterance
    def file_length_ms(self, path: Path) -> float:
        entry = self.timings.get(path.stem.removeprefix("ar_"))
        if entry:
            return float(entry["ms"])
        try:
            if path.suffix.lower() == ".wav":
                with wave.open(str(path)) as w:
                    return w.getnframes() * 1000.0 / w.getframerate()
            with path.open("rb") as f:
                return path.stat().st_size * 8 / _mp3_kbits(f.read(8192))
        except (OSError, EOFError, wave.Error):
            return 0.0

    def position_ms(self) -> float:
        """Position in the audio. The player reports it only now and then; in between our own clock counts.

        It may run ahead of a playing player by a moment only, because sound devices can start late.
        """
        rate = self.player.playbackRate() or 1.0
        playing = self.player.isPlaying()
        now = self.player.position() if playing else 0
        if now > 0 and now != self._clock_last:
            self._clock_last, self._clock_base = now, float(now)
            self._clock.restart()
        ahead = self._clock.elapsed()
        return self._clock_base + (min(ahead, 300) if playing else ahead) * rate

    def is_speaking(self) -> bool:
        """True until the utterance is really over, also when no sound device is available."""
        if self._active_worker is not None and self._worker_busy:
            return True
        if not self._clock.isValid():
            return False
        if self.player.isPlaying():
            self.position_ms()  # notices progress
            return self._clock.elapsed() < 5000  # a sound device that hangs must not block the lesson
        start = self._segment_end - self._length_ms if self._segment_end else 0
        return self._length_ms > 0 and self.position_ms() - start < self._length_ms

    def progress(self) -> float:
        """How much of the current utterance has been spoken, from 0 to 1."""
        if not self.is_speaking() or self._length_ms <= 0:
            return 0.0 if self.is_speaking() else 1.0
        start = self._segment_end - self._length_ms if self._segment_end else 0
        return max(0.0, min(1.0, (self.position_ms() - start) / self._length_ms))

    def current_timing(self, text: str) -> dict[str, Any] | None:
        """Word times for the text, if its bundled recording is the one being played."""
        key = bundled_audio_key(text)
        if self._last_played_file is not None and self._last_played_file.stem == f"ar_{key}":
            return self.timings.get(key)
        return None

    def stop_speaking(self) -> None:
        self._sequence.clear()
        self._sequence_timer.stop()
        self._segment_timer.stop()
        self._worker_busy = False
        self._clock.invalidate()
        self.player.stop()

    def play_sequence(self, texts: list[str]) -> None:
        """Speak several texts, each one after the previous has really ended."""
        self.stop_speaking()
        if not texts:
            return
        self._speak(texts[0])
        self._sequence = list(texts[1:])
        if self._sequence:
            self._sequence_timer.start()

    def _advance_sequence(self) -> None:
        if self.is_speaking():
            return
        if self._sequence:
            self._speak(self._sequence.pop(0))
        if not self._sequence:
            self._sequence_timer.stop()

    def word_segment(self, sentence: str, index: int) -> tuple[Path, tuple[int, int]] | None:
        """Where a word is spoken inside the bundled recording of its sentence."""
        path = find_bundled_audio(sentence)
        entry = self.timings.get(bundled_audio_key(sentence))
        segment = Timings.segment(entry, index) if entry else None
        return (path, segment) if path and segment else None

    def play_word(self, text: str, audio_url: str = "", sentence: str = "", index: int = -1, *,
                  slow: bool | None = None) -> None:
        """Speak one word: own recording, bundled word, or cut out of its sentence in the same voice."""
        found = None
        if not resolve_media_path(audio_url) and not find_bundled_audio(text) and sentence:
            found = self.word_segment(sentence, index)
        if found:
            self.stop_speaking()
            self.play_file(found[0], segment=found[1], slow=slow)
        else:
            self.play_arabic(text, audio_url, slow=slow)

    def play_arabic(self, text: str, audio_url: str = "", *, slow: bool | None = None) -> None:
        """Play pre-bundled 100% local Arabic audio first, or fall back to local TTS / optional HF."""
        self._sequence.clear()
        self._sequence_timer.stop()
        self._speak(text, audio_url, slow=slow)

    def _speak(self, text: str, audio_url: str = "", *, slow: bool | None = None) -> None:
        clean_text = (text or "").strip()
        if not clean_text:
            return
        use_slow = self.slow_mode if slow is None else slow
        self._worker_busy = False

        # 1. Custom/saved per-word audio file always wins (instant & 100% offline)
        local_audio = resolve_media_path(audio_url)
        if local_audio and local_audio.exists():
            self.play_file(local_audio, slow=use_slow)
            self.status_changed.emit(f"Audio (Lokal): {local_audio.name}")
            return

        # 2. Pre-bundled 100% Local Human-Like Neural Audio Pack (ZERO download, ZERO external TTS needed!)
        if self.voice_engine in ("auto", "bundled", "espeak", "system"):
            bundled = find_bundled_audio(clean_text)
            if bundled:
                self.play_file(bundled, slow=use_slow)
                self.status_changed.emit("Natürliche Neural-Stimme (ar-SA-HamedNeural · 100 % Lokal)")
                return

        self.status_changed.emit("Erzeuge arabische Aussprache…")
        worker = _TtsWorker(
            text=clean_text,
            engine=self.voice_engine,
            hf_model=self.hf_model,
            hf_token=self.hf_token,
            network_enabled=self.network_enabled,
            slow=use_slow,
            speech_rate=self.speech_rate,
            espeak_bin=self.espeak_bin,
        )
        worker.ready.connect(self._on_worker_ready)
        worker.failed.connect(self._on_worker_failed)
        worker.finished.connect(self._forget_worker)
        self._workers.add(worker)  # a running thread must not be destroyed, also when a newer request replaces it
        self._active_worker = worker
        self._worker_busy = True
        self.player.stop()
        self._last_played_file = None
        worker.start()

    def _forget_worker(self) -> None:
        self._workers.discard(self.sender())

    def _on_worker_ready(self, file_path: str, status_msg: str, rate: float) -> None:
        if self.sender() is not self._active_worker or not self._worker_busy:
            return  # an older request; something else is being spoken by now
        self._worker_busy = False
        p = Path(file_path)
        if p.exists():
            self.play_file(p, slow=False, rate=rate)
            self.status_changed.emit(status_msg)

    def _on_worker_failed(self, err_msg: str) -> None:
        if self.sender() is not self._active_worker or not self._worker_busy:
            return
        self._worker_busy = False
        self.status_changed.emit(err_msg)
        self.playback_error.emit(err_msg)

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
            out_path = target_path or (TEMP_DIR / "user_practice_recording.m4a")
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
            self.play_file(self.last_recording_path, slow=False, rate=1.0)
