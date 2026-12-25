"""View 4: Interactive 3-Mode Arabic Quiz (Audio+Image, Letter Position, Short/Long Minimal Pairs)."""

from __future__ import annotations

import random
from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.models import ProgressUpdateRequest
from qt_app.i18n import tr
from qt_app.widgets import MediaImageWidget


class QuizView(QWidget):
    """Module 4: Interactive Offline Arabic Quiz with persistent score tracking."""

    progress_changed = Signal()

    def __init__(self, store, audio, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"
        self.mode = "audio_image"
        self.answered = False
        self.correct_id = ""
        self.prompt_audio_text = ""
        self.prompt_audio_url = ""

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 20)
        root.setSpacing(14)

        head = QHBoxLayout()
        self.lbl_title = QLabel()
        self.lbl_title.setProperty("class", "h1")
        self.lbl_score = QLabel("0 / 0 ✓")
        self.lbl_score.setProperty("class", "badgeTeal")
        self.lbl_score.setStyleSheet("font-size: 14px; padding: 6px 14px;")
        head.addWidget(self.lbl_title)
        head.addStretch()
        head.addWidget(self.lbl_score)
        root.addLayout(head)

        mode_row = QHBoxLayout()
        self.btn_m1 = QPushButton()
        self.btn_m2 = QPushButton()
        self.btn_m3 = QPushButton()
        for btn, m in ((self.btn_m1, "audio_image"), (self.btn_m2, "position"), (self.btn_m3, "minimal_pair")):
            btn.setProperty("class", "pillBtn")
            btn.clicked.connect(lambda _=False, mode=m: self._set_mode(mode))
            mode_row.addWidget(btn)
        mode_row.addStretch()
        root.addLayout(mode_row)

        # Stage Card
        card = QFrame()
        card.setProperty("class", "card")
        clay = QVBoxLayout(card)
        clay.setContentsMargins(22, 18, 22, 18)
        clay.setSpacing(14)

        self.lbl_prompt_q = QLabel()
        self.lbl_prompt_q.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_prompt_q.setStyleSheet("font-size: 15px; font-weight: 700; color: #57534E;")

        self.lbl_prompt_ar = QLabel()
        self.lbl_prompt_ar.setProperty("class", "arabicWordBig")
        self.lbl_prompt_ar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.btn_play_prompt = QPushButton()
        self.btn_play_prompt.setProperty("class", "tealBtn")
        self.btn_play_prompt.clicked.connect(lambda: self.audio.play_arabic(self.prompt_audio_text, self.prompt_audio_url))

        clay.addWidget(self.lbl_prompt_q)
        clay.addWidget(self.lbl_prompt_ar)
        clay.addWidget(self.btn_play_prompt, alignment=Qt.AlignmentFlag.AlignCenter)

        self.options_grid = QGridLayout()
        self.options_grid.setSpacing(12)
        clay.addLayout(self.options_grid, 1)

        foot = QHBoxLayout()
        self.lbl_feedback = QLabel("")
        self.lbl_feedback.setStyleSheet("font-size: 14px; font-weight: 700;")
        self.btn_next = QPushButton()
        self.btn_next.setProperty("class", "primaryBtn")
        self.btn_next.clicked.connect(self.next_question)
        foot.addWidget(self.lbl_feedback, 1)
        foot.addWidget(self.btn_next)
        clay.addLayout(foot)

        root.addWidget(card, 1)
        self.refresh_labels()
        self.next_question(autoplay=False)

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.refresh_labels()
        self.next_question(autoplay=False)

    def refresh_labels(self) -> None:
        self.lbl_title.setText(tr(self.lang, "quizTitle"))
        self.btn_m1.setText(tr(self.lang, "qAudioImg"))
        self.btn_m2.setText(tr(self.lang, "qPos"))
        self.btn_m3.setText(tr(self.lang, "qPairs"))
        self.btn_play_prompt.setText(tr(self.lang, "playPrompt"))
        self.btn_next.setText(tr(self.lang, "nextQuestion"))
        for btn, m in ((self.btn_m1, "audio_image"), (self.btn_m2, "position"), (self.btn_m3, "minimal_pair")):
            btn.setProperty("active", "true" if self.mode == m else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        prog = self.store.get_progress()
        self.lbl_score.setText(f"{prog.get('quiz_correct', 0)} / {prog.get('quiz_total', 0)} ✓")

    def _set_mode(self, mode: str) -> None:
        self.mode = mode
        self.refresh_labels()
        self.next_question(autoplay=True)

    def _all_words(self) -> list[dict[str, Any]]:
        out = []
        for l in self.store.get_template().get("letters", []):
            for w in l.get("words", []):
                out.append({**w, "letter_name_de": l["name_de"], "letter_name_ar": l["name_ar"]})
        return out

    def _clear_options(self) -> None:
        while self.options_grid.count():
            item = self.options_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def next_question(self, autoplay: bool = True) -> None:
        self.answered = False
        self.lbl_feedback.setText("")
        self._clear_options()
        is_ar = self.lang == "ar"

        if self.mode == "audio_image":
            words = self._all_words()
            picked = random.sample(words, min(4, len(words)))
            target = random.choice(picked)
            self.correct_id = target["id"]
            self.prompt_audio_text = target["ar"]
            self.prompt_audio_url = target.get("audio_url", "")

            self.lbl_prompt_q.setText(
                "استمع إلى الكلمة العربية واختر الصورة الصحيحة:" if is_ar else "Höre das arabische Wort und wähle das passende Bild:"
            )
            self.lbl_prompt_ar.setText(target["ar"])
            self.lbl_prompt_ar.setVisible(True)

            for idx, opt in enumerate(picked):
                box = QFrame()
                box.setProperty("class", "softBox")
                bl = QVBoxLayout(box)
                bl.setContentsMargins(8, 8, 8, 8)
                bl.setSpacing(6)
                img = MediaImageWidget(radius=10)
                img.setMinimumHeight(125)
                img.set_media(opt["image_url"])
                btn = QPushButton(opt["hint_ar"] if is_ar else f"{opt['de']} ({opt['latin']})")
                btn.setProperty("class", "quizOption")
                btn.setProperty("optId", opt["id"])
                oid = opt["id"]
                btn.clicked.connect(lambda _=False, x=oid, b=btn: self._answer(x, b))
                img.clicked.connect(lambda x=oid, b=btn: self._answer(x, b))
                bl.addWidget(img, 1)
                bl.addWidget(btn)
                self.options_grid.addWidget(box, idx // 2, idx % 2)
            if autoplay:
                self.audio.play_arabic(self.prompt_audio_text, self.prompt_audio_url)
            return

        if self.mode == "position":
            target = random.choice(self._all_words())
            self.correct_id = target["position"]
            self.prompt_audio_text = target["ar"]
            self.prompt_audio_url = target.get("audio_url", "")
            self.lbl_prompt_q.setText(
                f"أين يقع حرف «{target['target_letter']}» في هذه الكلمة؟"
                if is_ar
                else f"Wo steht der Buchstabe „{target['target_letter']}“ ({target['letter_name_de']}) in diesem Wort?"
            )
            self.lbl_prompt_ar.setText(target["ar"])
            self.lbl_prompt_ar.setVisible(True)

            opts = [
                ("initial", tr(self.lang, "posInitial")),
                ("medial", tr(self.lang, "posMedial")),
                ("final", tr(self.lang, "posFinal")),
            ]
            for idx, (oid, label) in enumerate(opts):
                btn = QPushButton(label)
                btn.setProperty("class", "quizOption")
                btn.setProperty("optId", oid)
                btn.setMinimumHeight(74)
                btn.setFont(QFont("Amiri", 16, QFont.Weight.Bold))
                btn.clicked.connect(lambda _=False, x=oid, b=btn: self._answer(x, b))
                self.options_grid.addWidget(btn, 0, idx)
            return

        # Minimal & Vowel Pairs ear test
        pairs = self.store.get_template().get("word_pairs", [])
        pair = random.choice(pairs)
        side = random.choice(["a", "b"])
        target = pair[side]
        self.correct_id = side
        self.prompt_audio_text = target["ar"]
        self.prompt_audio_url = ""
        self.lbl_prompt_q.setText(
            f"استمع جيداً — أيّ الكلمتين سمعت؟ ({pair['focus_ar']})"
            if is_ar
            else f"Höre genau hin — welches Wort wurde gesprochen? ({pair['focus_de']})"
        )
        self.lbl_prompt_ar.setVisible(False)

        for idx, sk in enumerate(("a", "b")):
            s = pair[sk]
            sub = s.get("hint_ar", "") if is_ar else f"{s.get('latin', '')} · {s.get('de', '')}"
            bar = "━━━" if s["vowel"] == "lang" else "━"
            btn = QPushButton(f"{s['ar']}\n{bar}\n{sub}")
            btn.setProperty("class", "quizOption")
            btn.setProperty("optId", sk)
            btn.setMinimumHeight(125)
            btn.setFont(QFont("Amiri", 20, QFont.Weight.Bold))
            btn.clicked.connect(lambda _=False, x=sk, b=btn: self._answer(x, b))
            self.options_grid.addWidget(btn, 0, idx)
        if autoplay:
            self.audio.play_arabic(self.prompt_audio_text)

    def _answer(self, chosen_id: str, clicked_btn: QPushButton) -> None:
        if self.answered:
            return
        self.answered = True
        ok = chosen_id == self.correct_id

        prog = self.store.get_progress()
        new_total = prog.get("quiz_total", 0) + 1
        new_correct = prog.get("quiz_correct", 0) + (1 if ok else 0)
        self.store.save_progress(
            ProgressUpdateRequest(
                mastered_letters=prog.get("mastered_letters", []),
                mastered_words=prog.get("mastered_words", []),
                quiz_correct=new_correct,
                quiz_total=new_total,
            )
        )
        self.lbl_score.setText(f"{new_correct} / {new_total} ✓")
        self.progress_changed.emit()

        clicked_btn.setProperty("state", "correct" if ok else "wrong")
        clicked_btn.style().unpolish(clicked_btn)
        clicked_btn.style().polish(clicked_btn)

        if ok:
            self.lbl_feedback.setStyleSheet("color: #0F766E; font-weight: 700; font-size: 14px;")
            self.lbl_feedback.setText("إجابة صحيحة! أحسنت ✓" if self.lang == "ar" else "Richtig! Sehr gut gemacht ✓")
        else:
            self.lbl_feedback.setStyleSheet("color: #B91C1C; font-weight: 700; font-size: 14px;")
            self.lbl_feedback.setText("حاول مرّة أخرى مع السؤال التالي." if self.lang == "ar" else "Knapp daneben – hör es dir nochmal an!")
            # Highlight right option
            for i in range(self.options_grid.count()):
                w = self.options_grid.itemAt(i).widget()
                if not w:
                    continue
                for btn in w.findChildren(QPushButton) + ([w] if isinstance(w, QPushButton) else []):
                    if btn.property("optId") == self.correct_id:
                        btn.setProperty("state", "correct")
                        btn.style().unpolish(btn)
                        btn.style().polish(btn)
