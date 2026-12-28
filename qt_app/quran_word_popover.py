"""
Floating Scholarly Word Hover Popover ('Gelehrten-Wortkarte') for Bayan v11.0.0.

Appears instantly when hovering the mouse over ANY Arabic word in a Quranic story, showing:
  1. Vocalized Arabic word + German meaning + Arabic root (الجذر) + Part of Speech
  2. Syntactic Analysis (Naḥw / Iʿrāb) citing Ibn ʿAqīl (Sharḥ al-Alfiyya), Sībawaih, Ibn Hischām
  3. Semantic & Lexical Analysis (Dilāla / Balāgha) citing al-Chalīl ibn Aḥmad (Kitāb al-ʿAin),
     as-Suyūṭī (al-Itqān / al-Muzhir), ar-Rāghib al-Iṣfahānī (al-Mufradāt), al-Dschurdschānī, Ibn Manẓūr
"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget


class QuranWordHoverPopover(QFrame):
    """Crisp Figma floating tooltip showing meaning, syntactic (Naḥw) & semantic (Dilāla) scholar analysis."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(
            parent,
            Qt.WindowType.ToolTip
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setFixedWidth(430)
        self._dark = False

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(8)

        # Header: Arabic Word + German Meaning
        hdr = QHBoxLayout()
        hdr.setSpacing(10)
        self.lbl_ar = QLabel()
        self.lbl_ar.setFont(QFont("Amiri", 24, QFont.Weight.Bold))
        self.lbl_de = QLabel()
        self.lbl_de.setWordWrap(True)
        self.lbl_de.setStyleSheet("font-size: 15px; font-weight: 800;")
        hdr.addWidget(self.lbl_ar)
        hdr.addWidget(self.lbl_de, 1)
        lay.addLayout(hdr)

        # Meta badges: Root + POS
        meta = QHBoxLayout()
        meta.setSpacing(6)
        self.lbl_root = QLabel()
        self.lbl_pos = QLabel()
        meta.addWidget(self.lbl_root)
        meta.addWidget(self.lbl_pos)
        meta.addStretch(1)
        lay.addLayout(meta)

        # Box 1: Syntactic Analysis (Naḥw / Iʿrāb)
        self.box_syn = QFrame()
        sl = QVBoxLayout(self.box_syn)
        sl.setContentsMargins(10, 7, 10, 7)
        sl.setSpacing(3)
        self.lbl_syn_hdr = QLabel()
        self.lbl_syn_hdr.setWordWrap(True)
        self.lbl_syn_txt = QLabel()
        self.lbl_syn_txt.setWordWrap(True)
        sl.addWidget(self.lbl_syn_hdr)
        sl.addWidget(self.lbl_syn_txt)
        lay.addWidget(self.box_syn)

        # Box 2: Semantic / Lexical Analysis (Dilāla / Balāgha)
        self.box_sem = QFrame()
        ml = QVBoxLayout(self.box_sem)
        ml.setContentsMargins(10, 7, 10, 7)
        ml.setSpacing(3)
        self.lbl_sem_hdr = QLabel()
        self.lbl_sem_hdr.setWordWrap(True)
        self.lbl_sem_txt = QLabel()
        self.lbl_sem_txt.setWordWrap(True)
        ml.addWidget(self.lbl_sem_hdr)
        ml.addWidget(self.lbl_sem_txt)
        lay.addWidget(self.box_sem)

        self.lbl_hint = QLabel("🔊 Klick auf das Wort zum Anhören & Fixieren")
        self.lbl_hint.setAlignment(Qt.AlignmentFlag.AlignRight)
        lay.addWidget(self.lbl_hint)

        self.set_dark_mode(False)

    def set_dark_mode(self, dark: bool) -> None:
        self._dark = dark
        self.setObjectName("QuranWordPop")
        self.box_syn.setObjectName("PopSynBox")
        self.box_sem.setObjectName("PopSemBox")
        if dark:
            self.setStyleSheet(
                "QFrame#QuranWordPop { background-color: #161B22; border: 2px solid #6366F1; border-radius: 16px; color: #F1F5F9; }"
                "QLabel { background: transparent; border: none; }"
            )
            self.lbl_ar.setStyleSheet("color: #FDE68A; background: transparent; border: none;")
            self.lbl_de.setStyleSheet("color: #F8FAFC; font-size: 15px; font-weight: 800; background: transparent; border: none;")
            self.lbl_root.setStyleSheet("background: #1E1F3B; color: #A5B4FC; border: none; border-radius: 8px; padding: 2px 8px; font-size: 11px; font-weight: 700;")
            self.lbl_pos.setStyleSheet("background: #042F2E; color: #5EEAD4; border: none; border-radius: 8px; padding: 2px 8px; font-size: 11px; font-weight: 700;")
            self.box_syn.setStyleSheet("QFrame#PopSynBox { background: #1E293B; border: 1px solid #334155; border-radius: 10px; }")
            self.lbl_syn_hdr.setStyleSheet("color: #93C5FD; font-size: 11px; font-weight: 800; background: transparent; border: none;")
            self.lbl_syn_txt.setStyleSheet("color: #E2E8F0; font-size: 12px; background: transparent; border: none;")
            self.box_sem.setStyleSheet("QFrame#PopSemBox { background: #1A2421; border: 1px solid #115E59; border-radius: 10px; }")
            self.lbl_sem_hdr.setStyleSheet("color: #5EEAD4; font-size: 11px; font-weight: 800; background: transparent; border: none;")
            self.lbl_sem_txt.setStyleSheet("color: #E2E8F0; font-size: 12px; background: transparent; border: none;")
            self.lbl_hint.setStyleSheet("color: #94A3B8; font-size: 10px; font-weight: 600; background: transparent; border: none;")
        else:
            self.setStyleSheet(
                "QFrame#QuranWordPop { background-color: #FFFFFF; border: 2px solid #4F46E5; border-radius: 16px; color: #0F172A; }"
                "QLabel { background: transparent; border: none; }"
            )
            self.lbl_ar.setStyleSheet("color: #C2410C; background: transparent; border: none;")
            self.lbl_de.setStyleSheet("color: #0F172A; font-size: 15px; font-weight: 800; background: transparent; border: none;")
            self.lbl_root.setStyleSheet("background: #EEF2FF; color: #4338CA; border: none; border-radius: 8px; padding: 2px 8px; font-size: 11px; font-weight: 700;")
            self.lbl_pos.setStyleSheet("background: #CCFBF1; color: #0F766E; border: none; border-radius: 8px; padding: 2px 8px; font-size: 11px; font-weight: 700;")
            self.box_syn.setStyleSheet("QFrame#PopSynBox { background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 10px; }")
            self.lbl_syn_hdr.setStyleSheet("color: #1D4ED8; font-size: 11px; font-weight: 800; background: transparent; border: none;")
            self.lbl_syn_txt.setStyleSheet("color: #1E293B; font-size: 12px; background: transparent; border: none;")
            self.box_sem.setStyleSheet("QFrame#PopSemBox { background: #F0FDFA; border: 1px solid #99F6E4; border-radius: 10px; }")
            self.lbl_sem_hdr.setStyleSheet("color: #0F766E; font-size: 11px; font-weight: 800; background: transparent; border: none;")
            self.lbl_sem_txt.setStyleSheet("color: #1E293B; font-size: 12px; background: transparent; border: none;")
            self.lbl_hint.setStyleSheet("color: #64748B; font-size: 10px; font-weight: 600; background: transparent; border: none;")

    def show_for_word(self, anchor_widget: QWidget, word_data: dict[str, Any], *, dark: bool = False) -> None:
        if dark != self._dark:
            self.set_dark_mode(dark)

        self.lbl_ar.setText(str(word_data.get("ar", "")))
        self.lbl_de.setText(f"= {word_data.get('de', '')}")
        self.lbl_root.setText(f"Wurzel (الجذر): {word_data.get('root', '—')}")
        self.lbl_pos.setText(str(word_data.get("pos", "—")))

        self.lbl_syn_hdr.setText(f"📘 Syntaktisch (Naḥw) · {word_data.get('syntax_source', 'Ibn ʿAqīl')}")
        self.lbl_syn_txt.setText(str(word_data.get("syntax_de", "")))

        self.lbl_sem_hdr.setText(f"📗 Semantisch (Dilāla) · {word_data.get('semantic_source', 'al-Chalīl / as-Suyūṭī')}")
        self.lbl_sem_txt.setText(str(word_data.get("semantic_de", "")))

        self.adjustSize()

        # Position cleanly below or above hovered word without leaving window bounds
        win = anchor_widget.window()
        tl = anchor_widget.mapToGlobal(QPoint(0, 0))
        aw, ah = anchor_widget.width(), anchor_widget.height()
        pw, ph = self.width(), self.height()

        if win is not None:
            wtl = win.mapToGlobal(QPoint(0, 0))
            b_left, b_top = wtl.x() + 10, wtl.y() + 10
            b_right, b_bottom = wtl.x() + win.width() - 10, wtl.y() + win.height() - 10
        else:
            b_left, b_top, b_right, b_bottom = 10, 10, 1380, 860

        x = tl.x() + (aw - pw) // 2
        x = max(b_left, min(x, b_right - pw))

        y = tl.y() + ah + 10
        if y + ph > b_bottom:
            y = tl.y() - ph - 10
        y = max(b_top, min(y, b_bottom - ph))

        self.move(int(x), int(y))
        self.show()
        self.raise_()
