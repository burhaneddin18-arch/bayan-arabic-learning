"""Microphone recording as WAV and loudness curves for comparing pronunciation."""

from __future__ import annotations

import array
import sys
import wave
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtMultimedia import QAudio, QAudioDecoder, QAudioFormat, QAudioSource, QMediaDevices

MAX_SECONDS = 10


def to_mono16(raw: bytes, fmt: QAudioFormat) -> array.array:
    F = QAudioFormat.SampleFormat
    code, factor, zero = {F.Int16: ("h", 1, 0), F.Int32: ("i", 1 / 65536, 0),
                          F.Float: ("f", 32767, 0), F.UInt8: ("B", 256, 128)}[fmt.sampleFormat()]
    a = array.array(code)
    a.frombytes(raw[: len(raw) - len(raw) % a.itemsize])
    k = max(1, fmt.channelCount())
    if code == "h" and k == 1:
        return a
    return array.array("h", (max(-32768, min(32767, int((sum(a[i:i + k]) / k - zero) * factor)))
                             for i in range(0, len(a) - k + 1, k)))


def loudness_curve(samples, points: int = 120) -> list[float]:
    """Loudness in equal parts, without silence at both ends; the loudest part is 1."""
    top = max((abs(x) for x in samples), default=0)
    loud = [i for i in range(0, len(samples), 8) if abs(samples[i]) > top * 0.06]
    if not loud:
        return []
    samples = samples[loud[0]:loud[-1] + 1]
    n = min(points, len(samples))
    values = [max(abs(x) for x in samples[i * len(samples) // n:(i + 1) * len(samples) // n]) for i in range(n)]
    return [v / max(values) for v in values]


def write_wav(path: Path, samples: array.array, rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if sys.byteorder == "big":
        samples = array.array("h", samples)
        samples.byteswap()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())


class WavRecorder(QObject):
    finished = Signal(bool, str)  # saved?, reason: "", "short" or "silent"

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._source: QAudioSource | None = None
        self._data = bytearray()
        self._target = Path()
        self._limit = QTimer(self)
        self._limit.setSingleShot(True)
        self._limit.setInterval(MAX_SECONDS * 1000)
        self._limit.timeout.connect(self.stop)

    @property
    def running(self) -> bool:
        return self._source is not None

    def start(self, target: Path) -> str:
        """Returns "" or the reason why recording is not possible: "missing" or "blocked"."""
        device = QMediaDevices.defaultAudioInput()
        if device.isNull():
            return "missing"
        fmt = QAudioFormat()
        fmt.setSampleRate(44100)
        fmt.setChannelCount(1)
        fmt.setSampleFormat(QAudioFormat.SampleFormat.Int16)
        if not device.isFormatSupported(fmt):
            fmt = device.preferredFormat()
        self._fmt, self._target, self._data = fmt, target, bytearray()
        self._source = QAudioSource(device, fmt, self)
        self._io = self._source.start()
        if self._io is None or self._source.error() != QAudio.Error.NoError:
            self._source = None
            return "blocked"
        self._io.readyRead.connect(self._read)
        self._limit.start()
        return ""

    def _read(self) -> None:
        self._data += self._io.readAll().data()

    def cancel(self) -> None:
        if self._source:
            self._limit.stop()
            self._source.stop()
            self._source = None

    def stop(self) -> None:
        if not self._source:
            return
        self._read()
        self.cancel()
        self.store(to_mono16(bytes(self._data), self._fmt), self._fmt.sampleRate())

    def store(self, samples: array.array, rate: int) -> None:
        if len(samples) < rate // 5:
            self.finished.emit(False, "short")
        elif max(abs(x) for x in samples) < 300:
            self.finished.emit(False, "silent")
        else:
            write_wav(self._target, samples, rate)
            self.finished.emit(True, "")


class CurveReader(QObject):
    """Decodes a file, or a segment of it, in the background and hands over its curve."""

    _active: set[CurveReader] = set()

    def __init__(self, path: Path, done: Callable[[list[float]], None], segment: tuple[int, int] | None = None) -> None:
        super().__init__()
        self._done, self._segment, self._samples = done, segment, array.array("h")
        self._rate = 1
        self._decoder = QAudioDecoder(self)  # native sample rate: Qt can get stuck when it has to convert
        self._decoder.setSource(QUrl.fromLocalFile(str(path)))
        self._decoder.bufferReady.connect(self._buffer)
        self._decoder.finished.connect(self._end)
        self._decoder.error.connect(self._end)
        self._active.add(self)
        self._decoder.start()

    def _buffer(self) -> None:
        b = self._decoder.read()
        if not b.isValid():
            return
        self._rate = b.format().sampleRate()
        self._samples += to_mono16(bytes(b.constData()), b.format())

    def _end(self, *_args) -> None:
        if self not in self._active:
            return
        self._active.discard(self)
        s = self._samples
        if self._segment:
            s = s[self._segment[0] * self._rate // 1000:self._segment[1] * self._rate // 1000]
        self._done(loudness_curve(s))
        self.deleteLater()
