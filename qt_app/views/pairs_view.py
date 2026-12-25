"""View 3: Word Pairs & Groups Selector (Multi-letter, Minimal Pairs & Short/Long Vowel Pairs)."""

from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.models import CarouselFilterRequest
from qt_app.i18n import tr


class PairsView(QScrollArea):
    """Module 3: Select letter groups, positions, vowels, and minimal pairs -> launch custom carousel."""

    launch_carousel = Signal(object)  # CarouselFilterRequest

    def __init__(self, store, audio, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.store = store
        self.audio = audio
        self.lang = "de"
        self.selected_letters: set[str] = set()
        self.selected_pairs: set[str] = set()
        self.pair_cat = "all"

        self.setWidgetResizable(True)
        root = QWidget()
        self.setWidget(root)
        lay = QVBoxLayout(root)
        lay.setContentsMargins(18, 16, 18, 24)
        lay.setSpacing(14)

        # Header
        head = QHBoxLayout()
        tbox = QVBoxLayout()
        self.lbl_title = QLabel()
        self.lbl_title.setProperty("class", "h1")
        self.lbl_sub = QLabel()
        self.lbl_sub.setProperty("class", "muted")
        tbox.addWidget(self.lbl_title)
        tbox.addWidget(self.lbl_sub)
        head.addLayout(tbox, 1)

        self.btn_launch = QPushButton()
        self.btn_launch.setProperty("class", "primaryBtn")
        self.btn_launch.clicked.connect(self._emit_launch)
        head.addWidget(self.btn_launch)
        lay.addLayout(head)

        # Group Builder Card
        grp_card = QFrame()
        grp_card.setProperty("class", "card")
        glay = QVBoxLayout(grp_card)
        glay.setContentsMargins(16, 14, 16, 14)
        glay.setSpacing(10)

        preset_row = QHBoxLayout()
        self.btn_g1 = QPushButton()
        self.btn_g1.setProperty("class", "secondaryBtn")
        self.btn_g1.clicked.connect(lambda: self._add_preset(["alif", "ba", "ta", "tha"]))
        self.btn_throat = QPushButton()
        self.btn_throat.setProperty("class", "secondaryBtn")
        self.btn_throat.clicked.connect(lambda: self._add_zone("throat"))
        self.btn_emph = QPushButton()
        self.btn_emph.setProperty("class", "secondaryBtn")
        self.btn_emph.clicked.connect(lambda: self._add_zone("emphatic"))
        self.btn_clear = QPushButton()
        self.btn_clear.setProperty("class", "secondaryBtn")
        self.btn_clear.clicked.connect(self._clear_all)
        for b in (self.btn_g1, self.btn_throat, self.btn_emph, self.btn_clear):
            preset_row.addWidget(b)
        preset_row.addStretch()
        glay.addLayout(preset_row)

        self.letter_grid = QGridLayout()
        self.letter_grid.setSpacing(6)
        glay.addLayout(self.letter_grid)

        # Position & Vowel filter checkboxes
        cb_row = QHBoxLayout()
        self.cb_init = QCheckBox()
        self.cb_med = QCheckBox()
        self.cb_fin = QCheckBox()
        self.cb_short = QCheckBox()
        self.cb_long = QCheckBox()
        for cb in (self.cb_init, self.cb_med, self.cb_fin, self.cb_short, self.cb_long):
            cb_row.addWidget(cb)
        cb_row.addStretch()
        glay.addLayout(cb_row)
        lay.addWidget(grp_card)

        # Category Filter Bar for Pairs
        cat_row = QHBoxLayout()
        self.btn_cat_all = QPushButton()
        self.btn_cat_vow = QPushButton()
        self.btn_cat_art = QPushButton()
        for b, cid in ((self.btn_cat_all, "all"), (self.btn_cat_vow, "vokal"), (self.btn_cat_art, "artikulation")):
            b.setProperty("class", "pillBtn")
            b.clicked.connect(lambda _=False, c=cid: self._set_cat(c))
            cat_row.addWidget(b)
        cat_row.addStretch()
        lay.addLayout(cat_row)

        # Pairs 2-Column Grid
        self.pairs_grid = QGridLayout()
        self.pairs_grid.setSpacing(12)
        lay.addLayout(self.pairs_grid)
        lay.addStretch()

        self.refresh()

    def set_language(self, lang: str) -> None:
        self.lang = lang
        self.refresh()

    def _set_cat(self, cat: str) -> None:
        self.pair_cat = cat
        self.refresh()

    def _add_preset(self, ids: list[str]) -> None:
        self.selected_letters.update(ids)
        self.refresh()

    def _add_zone(self, zone: str) -> None:
        for l in self.store.get_template().get("letters", []):
            if l["zone"] == zone:
                self.selected_letters.add(l["id"])
        self.refresh()

    def _clear_all(self) -> None:
        self.selected_letters.clear()
        self.selected_pairs.clear()
        for cb in (self.cb_init, self.cb_med, self.cb_fin, self.cb_short, self.cb_long):
            cb.setChecked(False)
        self.refresh()

    def _emit_launch(self) -> None:
        positions = []
        if self.cb_init.isChecked():
            positions.append("initial")
        if self.cb_med.isChecked():
            positions.append("medial")
        if self.cb_fin.isChecked():
            positions.append("final")
        vowels = []
        if self.cb_short.isChecked():
            vowels.append("kurz")
        if self.cb_long.isChecked():
            vowels.append("lang")
        req = CarouselFilterRequest(
            letter_ids=sorted(self.selected_letters),
            positions=positions,
            vowel_types=vowels,
            pair_ids=sorted(self.selected_pairs),
        )
        self.launch_carousel.emit(req)

    def _clear_layout(self, layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def refresh(self) -> None:
        is_ar = self.lang == "ar"
        self.lbl_title.setText(tr(self.lang, "pairsTitle"))
        self.lbl_sub.setText(tr(self.lang, "pairsSub"))
        self.btn_launch.setText(tr(self.lang, "launchCustom"))
        self.btn_g1.setText(tr(self.lang, "grp1"))
        self.btn_throat.setText(tr(self.lang, "grpThroat"))
        self.btn_emph.setText(tr(self.lang, "grpEmph"))
        self.btn_clear.setText(tr(self.lang, "clearSel"))
        self.cb_init.setText(tr(self.lang, "posInitial"))
        self.cb_med.setText(tr(self.lang, "posMedial"))
        self.cb_fin.setText(tr(self.lang, "posFinal"))
        self.cb_short.setText(tr(self.lang, "vowelShort"))
        self.cb_long.setText(tr(self.lang, "vowelLong"))

        self.btn_cat_all.setText(tr(self.lang, "catAll"))
        self.btn_cat_vow.setText(tr(self.lang, "catVowel"))
        self.btn_cat_art.setText(tr(self.lang, "catArt"))
        for b, cid in ((self.btn_cat_all, "all"), (self.btn_cat_vow, "vokal"), (self.btn_cat_art, "artikulation")):
            b.setProperty("active", "true" if self.pair_cat == cid else "false")
            b.style().unpolish(b)
            b.style().polish(b)

        # Render 28 multi-select letter buttons (RTL)
        self._clear_layout(self.letter_grid)
        letters = self.store.get_template().get("letters", [])
        cols = 14
        for idx, l in enumerate(letters):
            r = idx // cols
            c = (cols - 1) - (idx % cols)
            btn = QPushButton(f"{l['letter']}\n{l['name_ar'] if is_ar else l['name_de']}")
            btn.setProperty("class", "letterChip")
            btn.setProperty("active", "true" if l["id"] in self.selected_letters else "false")
            btn.setMinimumHeight(54)
            btn.setFont(QFont("Amiri", 12))
            lid = l["id"]
            btn.clicked.connect(lambda _=False, x=lid: self._toggle_letter(x))
            self.letter_grid.addWidget(btn, r, c)

        # Render Minimal & Vowel Pairs
        self._clear_layout(self.pairs_grid)
        pairs = [
            p for p in self.store.get_template().get("word_pairs", [])
            if self.pair_cat == "all" or p["category"] == self.pair_cat
        ]
        for idx, p in enumerate(pairs):
            card = QFrame()
            card.setProperty("class", "card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(14, 12, 14, 12)
            cl.setSpacing(8)

            top = QHBoxLayout()
            badge = QLabel(p["category_label_ar"] if is_ar else p["category_label_de"])
            badge.setProperty("class", "badgeTeal" if p["category"] == "artikulation" else "badgeCedar")
            chk = QCheckBox(tr(self.lang, "includePair"))
            chk.setChecked(p["id"] in self.selected_pairs)
            pid = p["id"]
            chk.toggled.connect(lambda checked, x=pid: self._toggle_pair(x, checked))
            top.addWidget(badge)
            top.addStretch()
            top.addWidget(chk)
            cl.addLayout(top)

            focus = QLabel(p["focus_ar"] if is_ar else p["focus_de"])
            focus.setProperty("class", "h3")
            focus.setWordWrap(True)
            cl.addWidget(focus)

            sides = QHBoxLayout()
            sides.setSpacing(8)
            for key in ("a", "b"):
                s = p[key]
                bar = "━━━" if s["vowel"] == "lang" else "━"
                sub = s.get("hint_ar", "") if is_ar else f"{s.get('latin', '')} · {s.get('de', '')}"
                sb = QPushButton(f"{s['ar']}\n{bar}\n{sub}")
                sb.setProperty("class", "vowelTile")
                sb.setMinimumHeight(86)
                sb.setFont(QFont("Amiri", 15, QFont.Weight.Bold))
                ar_t = s["ar"]
                sb.clicked.connect(lambda _=False, txt=ar_t: self.audio.play_arabic(txt))
                sides.addWidget(sb)
            cl.addLayout(sides)

            tip = QLabel(p["tip_ar"] if is_ar else p["tip_de"])
            tip.setProperty("class", "muted")
            tip.setWordWrap(True)
            cl.addWidget(tip)

            cmp_btn = QPushButton(tr(self.lang, "comparePair"))
            cmp_btn.setProperty("class", "tealBtn")
            a_txt, b_txt = p["a"]["ar"], p["b"]["ar"]
            cmp_btn.clicked.connect(lambda _=False, a=a_txt, b=b_txt: self._compare(a, b))
            cl.addWidget(cmp_btn, alignment=Qt.AlignmentFlag.AlignLeft)

            self.pairs_grid.addWidget(card, idx // 2, idx % 2)

    def _toggle_letter(self, lid: str) -> None:
        if lid in self.selected_letters:
            self.selected_letters.remove(lid)
        else:
            self.selected_letters.add(lid)
        self.refresh()

    def _toggle_pair(self, pid: str, checked: bool) -> None:
        if checked:
            self.selected_pairs.add(pid)
        else:
            self.selected_pairs.discard(pid)

    def _compare(self, a: str, b: str) -> None:
        self.audio.play_arabic(a)
        QTimer.singleShot(1100, lambda: self.audio.play_arabic(b))
