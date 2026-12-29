"""Small window next to an Arabic word: pronunciation, meaning, and what the word does in its sentence."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QFont, QGuiApplication
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget

from app.arabic import syllables
from qt_app.theme import THEMES


class QuranWordPopover(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(
            parent,
            Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setObjectName("QuranWordPop")
        self.setFixedWidth(400)
        self.lang = "de"
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 12, 18, 14)
        lay.setSpacing(5)
        self.lbl_ar, self.lbl_sound, self.lbl_de = QLabel(), QLabel(), QLabel()
        self.lbl_form, self.lbl_role, self.lbl_hint = QLabel(), QLabel(), QLabel()
        self.lbl_ar.setFont(QFont("Amiri", 30, QFont.Weight.Bold))
        for lb in (self.lbl_ar, self.lbl_sound, self.lbl_de):
            lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        for lb in (self.lbl_ar, self.lbl_sound, self.lbl_de, self.lbl_form, self.lbl_role, self.lbl_hint):
            lb.setWordWrap(True)
            lay.addWidget(lb)
        self.set_theme("warm")

    def set_theme(self, theme: str) -> None:
        c = THEMES.get(theme, THEMES["warm"])
        self.setStyleSheet(
            f"QFrame#QuranWordPop {{ background: {c['surface']}; border: 2px solid {c['indigo']}; border-radius: 14px; }}"
            f"QLabel {{ background: transparent; border: none; color: {c['text']}; font-size: 13px; }}"
        )
        self.lbl_ar.setStyleSheet(f"color: {c['primary']}; font-family: Amiri; font-size: 38px;")
        self.lbl_sound.setStyleSheet(f"color: {c['teal']}; font-size: 18px; font-weight: 700;")
        self.lbl_de.setStyleSheet("font-size: 17px; font-weight: 800;")
        self.lbl_hint.setStyleSheet(f"color: {c['muted']}; font-size: 11px;")

    def set_word(self, w: dict[str, Any]) -> None:
        self.lbl_ar.setText(str(w.get("ar", "")).strip(" .,:؟،()"))
        self.lbl_sound.setText(" · ".join(syllables(str(w.get("ar", "")))))
        self.lbl_de.setText(str(w.get("de", "")))
        form = [f"<b>{w.get('pos', '')}</b> ({w.get('pos_ar', '')})"]
        if w.get("root", "—") != "—":
            form.append(f"Wurzel: \u2068{w['root']}\u2069")
        if w.get("parts_de"):
            form.append(f"Bausteine: {w['parts_de']}")
        self.lbl_form.setText("<br>".join(form))
        self.lbl_role.setVisible(bool(w.get("role")))
        self.lbl_role.setText(f"<b>{w.get('role', '')}</b> ({w.get('role_ar', '')})<br>{w.get('role_de', '')}")
        self.lbl_hint.setText("انقر على الكلمة لسماعها ببطء." if self.lang == "ar" else "Klick auf das Wort: langsam anhören")

    def show_for_word(self, w: dict[str, Any], word: QRect, bounds: QRect) -> None:
        """Below the word, or above it when there is no room; both rectangles in screen coordinates."""
        self.set_word(w)
        self.layout().activate()
        self.setFixedHeight(max(self.layout().totalHeightForWidth(self.width()), 60))
        screen = QGuiApplication.screenAt(word.center())
        if screen:
            bounds = bounds.intersected(screen.availableGeometry())
        x = max(bounds.left() + 6, min(word.center().x() - self.width() // 2, bounds.right() - self.width() - 6))
        y = word.bottom() + 8
        if y + self.height() > bounds.bottom():
            y = word.top() - self.height() - 8
        self.move(x, max(bounds.top() + 6, y))
        self.show()
        self.raise_()
