"""Warm editorial Paper & Ink Qt StyleSheet (QSS) for Bayan Qt6 Desktop."""

QSS_THEME = """
QMainWindow, QWidget#CentralRoot {
    background-color: #F7F3EB;
    color: #1C1917;
    font-family: "Noto Sans", "Segoe UI", "Ubuntu", sans-serif;
    font-size: 13px;
}

QFrame#TopBar {
    background-color: #FFFDF9;
    border-bottom: 1px solid #E5DDD0;
}

QLabel#BrandGlyph {
    background-color: #B45309;
    color: #FFFDF9;
    border-radius: 10px;
    padding: 5px 12px;
    font-family: "Amiri", "Noto Naskh Arabic", serif;
    font-size: 20px;
    font-weight: 700;
}

QLabel#BrandTitle {
    font-size: 14px;
    font-weight: 700;
    color: #1C1917;
}

QLabel#BrandSub {
    font-size: 11px;
    color: #78716C;
}

QFrame#NavPillBar {
    background-color: #F0E9DC;
    border-radius: 18px;
    padding: 3px;
}

QPushButton[class="navTab"] {
    background: transparent;
    border: none;
    border-radius: 15px;
    padding: 6px 13px;
    color: #57534E;
    font-weight: 600;
    font-size: 12px;
}

QPushButton[class="navTab"]:hover {
    color: #1C1917;
    background-color: rgba(255, 253, 249, 0.55);
}

QPushButton[class="navTab"][active="true"] {
    background-color: #FFFDF9;
    color: #1C1917;
    border: 1px solid #E5DDD0;
}

QFrame[class="card"] {
    background-color: #FFFDF9;
    border: 1px solid #E5DDD0;
    border-radius: 18px;
}

QFrame[class="softBox"] {
    background-color: #F7F3EB;
    border: 1px solid #E5DDD0;
    border-radius: 14px;
}

QFrame[class="hintBox"] {
    background-color: #E8F4F2;
    border: 1px solid #C9E5E0;
    border-radius: 12px;
}

QLabel[class="h1"] {
    font-size: 22px;
    font-weight: 700;
    color: #1C1917;
}

QLabel[class="h2"] {
    font-size: 16px;
    font-weight: 700;
    color: #1C1917;
}

QLabel[class="h3"] {
    font-size: 13px;
    font-weight: 700;
    color: #1C1917;
}

QLabel[class="muted"] {
    color: #6B655F;
    font-size: 12px;
}

QLabel[class="arabicHero"] {
    font-family: "Amiri", "Noto Naskh Arabic", serif;
    font-size: 46px;
    font-weight: 700;
    color: #B45309;
    background-color: #FDF3E7;
    border: 1px solid #F0D9BE;
    border-radius: 16px;
}

QLabel[class="arabicWordBig"] {
    font-family: "Amiri", "Noto Naskh Arabic", serif;
    font-size: 48px;
    font-weight: 700;
    color: #1C1917;
}

QLabel[class="arabicSentence"] {
    font-family: "Amiri", "Noto Naskh Arabic", serif;
    font-size: 24px;
    color: #1C1917;
}

QLabel[class="badgeCedar"] {
    background-color: #FDF3E7;
    color: #B45309;
    border: 1px solid #F0D9BE;
    border-radius: 11px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}

QLabel[class="badgeTeal"] {
    background-color: #E8F4F2;
    color: #0F766E;
    border: 1px solid #C5E4DF;
    border-radius: 11px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}

QLabel[class="badgeNeutral"] {
    background-color: #F0E9DC;
    color: #57534E;
    border-radius: 11px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 600;
}

QPushButton[class="primaryBtn"] {
    background-color: #B45309;
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 600;
}
QPushButton[class="primaryBtn"]:hover { background-color: #92400E; }
QPushButton[class="primaryBtn"]:disabled { background-color: #D6C7B6; color: #F7F3EB; }

QPushButton[class="tealBtn"] {
    background-color: #0F766E;
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 600;
}
QPushButton[class="tealBtn"]:hover { background-color: #115E59; }
QPushButton[class="tealBtn"]:disabled { background-color: #B9D4D0; }

QPushButton[class="blueBtn"] {
    background-color: #1D4ED8;
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 600;
}
QPushButton[class="blueBtn"]:hover { background-color: #1E40AF; }
QPushButton[class="blueBtn"][recording="true"] { background-color: #B91C1C; }

QPushButton[class="secondaryBtn"] {
    background-color: #F0E9DC;
    color: #1C1917;
    border: 1px solid #E5DDD0;
    border-radius: 10px;
    padding: 6px 13px;
    font-weight: 600;
}
QPushButton[class="secondaryBtn"]:hover { background-color: #E6DDD0; }
QPushButton[class="secondaryBtn"]:disabled { color: #A8A29E; background-color: #F5F0E7; }

QPushButton[class="pillBtn"] {
    background-color: #FFFDF9;
    color: #57534E;
    border: 1px solid #E5DDD0;
    border-radius: 14px;
    padding: 5px 12px;
    font-weight: 600;
    font-size: 12px;
}
QPushButton[class="pillBtn"]:hover { border-color: #B45309; color: #1C1917; }
QPushButton[class="pillBtn"][active="true"] {
    background-color: #1C1917;
    color: #FFFFFF;
    border-color: #1C1917;
}

QPushButton[class="letterChip"] {
    background-color: #FFFDF9;
    border: 1px solid #E5DDD0;
    border-radius: 11px;
    padding: 4px 2px;
    color: #1C1917;
    font-weight: 600;
}
QPushButton[class="letterChip"]:hover { border-color: #B45309; background-color: #FDF8F0; }
QPushButton[class="letterChip"][active="true"] {
    background-color: #B45309;
    border-color: #B45309;
    color: #FFFFFF;
}
QPushButton[class="letterChip"][mastered="true"] {
    border: 2px solid #0F766E;
}

QPushButton[class="vowelTile"] {
    background-color: #F7F3EB;
    border: 1px solid #E5DDD0;
    border-radius: 12px;
    padding: 8px 6px;
    color: #1C1917;
}
QPushButton[class="vowelTile"]:hover {
    background-color: #E8F4F2;
    border-color: #0F766E;
}

QPushButton[class="quizOption"] {
    background-color: #F7F3EB;
    border: 2px solid #E5DDD0;
    border-radius: 14px;
    padding: 10px;
    color: #1C1917;
    font-weight: 600;
}
QPushButton[class="quizOption"]:hover { border-color: #B45309; }
QPushButton[class="quizOption"][state="correct"] {
    background-color: #E8F4F2;
    border-color: #0F766E;
}
QPushButton[class="quizOption"][state="wrong"] {
    background-color: #FEF2F2;
    border-color: #B91C1C;
}

QComboBox, QLineEdit {
    background-color: #FFFDF9;
    border: 1px solid #D3C7B5;
    border-radius: 9px;
    padding: 6px 10px;
    color: #1C1917;
}
QComboBox:focus, QLineEdit:focus { border-color: #B45309; }
QLineEdit:disabled, QPushButton:disabled { opacity: 0.55; }

QScrollArea { border: none; background: transparent; }
QScrollArea > QWidget > QWidget { background: transparent; }

QProgressBar {
    background-color: #F0E9DC;
    border: none;
    border-radius: 4px;
    height: 7px;
}
QProgressBar::chunk {
    background-color: #B45309;
    border-radius: 4px;
}
"""
