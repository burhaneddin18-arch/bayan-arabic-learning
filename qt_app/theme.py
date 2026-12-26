"""Modern Multi-Theme Qt StyleSheet (QSS) for Bayan Qt6 Desktop: Warm Editorial, Modern Slate Dark, & Oasis."""

from __future__ import annotations


THEMES: dict[str, dict[str, str]] = {
    "warm": {
        "bg": "#F7F3EB",
        "surface": "#FFFDF9",
        "soft": "#F2ECE0",
        "pill_bg": "#EFE8DA",
        "border": "#E3D9C8",
        "border_strong": "#CFC2AE",
        "text": "#1C1917",
        "muted": "#6B655F",
        "nav_text": "#57534E",
        "primary": "#B45309",
        "primary_hover": "#92400E",
        "primary_soft": "#FDF3E7",
        "primary_border": "#F0D9BE",
        "teal": "#0F766E",
        "teal_hover": "#115E59",
        "teal_soft": "#E8F4F2",
        "teal_border": "#C5E4DF",
        "blue": "#1D4ED8",
        "blue_hover": "#1E40AF",
        "pill_active_bg": "#1C1917",
        "pill_active_fg": "#FFFFFF",
        "wrong_bg": "#FEF2F2",
        "wrong_border": "#B91C1C",
        "menu_hover": "#EFE8DA",
    },
    "dark": {
        "bg": "#0F172A",
        "surface": "#1E293B",
        "soft": "#162033",
        "pill_bg": "#0B1220",
        "border": "#334155",
        "border_strong": "#475569",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "nav_text": "#CBD5E1",
        "primary": "#D97706",
        "primary_hover": "#B45309",
        "primary_soft": "#2A1F14",
        "primary_border": "#78350F",
        "teal": "#0D9488",
        "teal_hover": "#0F766E",
        "teal_soft": "#122B2B",
        "teal_border": "#115E59",
        "blue": "#2563EB",
        "blue_hover": "#1D4ED8",
        "pill_active_bg": "#F59E0B",
        "pill_active_fg": "#0F172A",
        "wrong_bg": "#3A1519",
        "wrong_border": "#EF4444",
        "menu_hover": "#334155",
    },
    "oasis": {
        "bg": "#F1F7F6",
        "surface": "#FFFFFF",
        "soft": "#E6F1EF",
        "pill_bg": "#DCECE9",
        "border": "#CBE0DC",
        "border_strong": "#A9CAC4",
        "text": "#0F172A",
        "muted": "#475569",
        "nav_text": "#334155",
        "primary": "#0F766E",
        "primary_hover": "#115E59",
        "primary_soft": "#E6F6F3",
        "primary_border": "#B5E2DA",
        "teal": "#2563EB",
        "teal_hover": "#1D4ED8",
        "teal_soft": "#E8F0FE",
        "teal_border": "#BFDBFE",
        "blue": "#2563EB",
        "blue_hover": "#1D4ED8",
        "pill_active_bg": "#0F766E",
        "pill_active_fg": "#FFFFFF",
        "wrong_bg": "#FEF2F2",
        "wrong_border": "#DC2626",
        "menu_hover": "#DCECE9",
    },
}


def get_stylesheet(theme_name: str = "warm") -> str:
    p = THEMES.get(theme_name, THEMES["warm"])
    return f"""
QMainWindow, QWidget#CentralRoot, QDialog {{
    background-color: {p['bg']};
    color: {p['text']};
    font-family: "Noto Sans", "Segoe UI", "Ubuntu", sans-serif;
    font-size: 13px;
}}

QMenuBar {{
    background-color: {p['surface']};
    color: {p['text']};
    border-bottom: 1px solid {p['border']};
    padding: 4px 10px;
    font-weight: 600;
    font-size: 12px;
}}
QMenuBar::item {{
    background: transparent;
    padding: 5px 11px;
    border-radius: 7px;
    margin: 0px 2px;
}}
QMenuBar::item:selected {{
    background-color: {p['menu_hover']};
    color: {p['text']};
}}
QMenu {{
    background-color: {p['surface']};
    color: {p['text']};
    border: 1px solid {p['border_strong']};
    border-radius: 10px;
    padding: 6px;
}}
QMenu::item {{
    padding: 7px 22px 7px 14px;
    border-radius: 6px;
}}
QMenu::item:selected {{
    background-color: {p['primary']};
    color: #FFFFFF;
}}
QMenu::separator {{
    height: 1px;
    background: {p['border']};
    margin: 5px 8px;
}}

QStatusBar {{
    background-color: {p['surface']};
    color: {p['muted']};
    border-top: 1px solid {p['border']};
    font-size: 12px;
}}

QFrame#TopBar {{
    background-color: {p['surface']};
    border-bottom: 1px solid {p['border']};
}}

QLabel#BrandGlyph {{
    background-color: {p['primary']};
    color: #FFFFFF;
    border-radius: 11px;
    padding: 5px 12px;
    font-family: "Amiri", "Noto Naskh Arabic", serif;
    font-size: 20px;
    font-weight: 700;
}}

QLabel#BrandTitle {{
    font-size: 14px;
    font-weight: 700;
    color: {p['text']};
}}

QLabel#BrandSub {{
    font-size: 11px;
    color: {p['muted']};
}}

QFrame#NavPillBar {{
    background-color: {p['pill_bg']};
    border-radius: 18px;
    padding: 3px;
}}

QPushButton[class="navTab"] {{
    background: transparent;
    border: none;
    border-radius: 14px;
    padding: 6px 9px;
    color: {p['nav_text']};
    font-weight: 600;
    font-size: 12px;
}}

QPushButton[class="navTab"]:hover {{
    color: {p['text']};
    background-color: {p['soft']};
}}

QPushButton[class="navTab"][active="true"] {{
    background-color: {p['surface']};
    color: {p['text']};
    border: 1px solid {p['border']};
}}

QFrame[class="card"] {{
    background-color: {p['surface']};
    border: 1px solid {p['border']};
    border-radius: 16px;
}}

QFrame[class="softBox"] {{
    background-color: {p['soft']};
    border: 1px solid {p['border']};
    border-radius: 14px;
}}

QFrame[class="hintBox"] {{
    background-color: {p['teal_soft']};
    border: 1px solid {p['teal_border']};
    border-radius: 12px;
}}

QFrame[class="proverbBox"] {{
    background-color: {p['primary_soft']};
    border: 1.5px solid {p['primary_border']};
    border-radius: 14px;
}}

QLabel {{ color: {p['text']}; }}
QLabel[class="h1"] {{ font-size: 22px; font-weight: 700; color: {p['text']}; }}
QLabel[class="h2"] {{ font-size: 16px; font-weight: 700; color: {p['text']}; }}
QLabel[class="h3"] {{ font-size: 13px; font-weight: 700; color: {p['text']}; }}
QLabel[class="muted"] {{ color: {p['muted']}; font-size: 12px; }}

QLabel[class="arabicHero"] {{
    font-family: "Amiri", "Noto Naskh Arabic", serif;
    font-size: 46px;
    font-weight: 700;
    color: {p['primary']};
    background-color: {p['primary_soft']};
    border: 1px solid {p['primary_border']};
    border-radius: 16px;
}}

QLabel[class="arabicWordBig"] {{
    font-family: "Amiri", "Noto Naskh Arabic", serif;
    font-size: 48px;
    font-weight: 700;
    color: {p['text']};
}}

QLabel[class="arabicSentence"] {{
    font-family: "Amiri", "Noto Naskh Arabic", serif;
    font-size: 23px;
    color: {p['text']};
}}

QLabel[class="badgeCedar"] {{
    background-color: {p['primary_soft']};
    color: {p['primary']};
    border: 1px solid {p['primary_border']};
    border-radius: 11px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}}

QLabel[class="badgeTeal"] {{
    background-color: {p['teal_soft']};
    color: {p['teal']};
    border: 1px solid {p['teal_border']};
    border-radius: 11px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}}

QLabel[class="badgeNeutral"] {{
    background-color: {p['pill_bg']};
    color: {p['nav_text']};
    border-radius: 11px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 600;
}}

QPushButton[class="primaryBtn"] {{
    background-color: {p['primary']};
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 600;
}}
QPushButton[class="primaryBtn"]:hover {{ background-color: {p['primary_hover']}; }}
QPushButton[class="primaryBtn"]:disabled {{ background-color: {p['border_strong']}; color: {p['muted']}; }}

QPushButton[class="tealBtn"] {{
    background-color: {p['teal']};
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 600;
}}
QPushButton[class="tealBtn"]:hover {{ background-color: {p['teal_hover']}; }}
QPushButton[class="tealBtn"]:disabled {{ background-color: {p['border_strong']}; color: {p['muted']}; }}

QPushButton[class="blueBtn"] {{
    background-color: {p['blue']};
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 600;
}}
QPushButton[class="blueBtn"]:hover {{ background-color: {p['blue_hover']}; }}
QPushButton[class="blueBtn"][recording="true"] {{ background-color: #B91C1C; }}

QPushButton[class="secondaryBtn"] {{
    background-color: {p['pill_bg']};
    color: {p['text']};
    border: 1px solid {p['border']};
    border-radius: 10px;
    padding: 6px 12px;
    font-weight: 600;
}}
QPushButton[class="secondaryBtn"]:hover {{ background-color: {p['soft']}; border-color: {p['primary']}; }}
QPushButton[class="secondaryBtn"]:disabled {{ color: {p['muted']}; }}

QPushButton[class="pillBtn"] {{
    background-color: {p['surface']};
    color: {p['nav_text']};
    border: 1px solid {p['border']};
    border-radius: 14px;
    padding: 5px 12px;
    font-weight: 600;
    font-size: 12px;
}}
QPushButton[class="pillBtn"]:hover {{ border-color: {p['primary']}; color: {p['text']}; }}
QPushButton[class="pillBtn"][active="true"] {{
    background-color: {p['pill_active_bg']};
    color: {p['pill_active_fg']};
    border-color: {p['pill_active_bg']};
}}

QPushButton[class="letterChip"] {{
    background-color: {p['surface']};
    border: 1px solid {p['border']};
    border-radius: 11px;
    padding: 4px 2px;
    color: {p['text']};
    font-weight: 600;
}}
QPushButton[class="letterChip"]:hover {{ border-color: {p['primary']}; background-color: {p['primary_soft']}; }}
QPushButton[class="letterChip"][active="true"] {{
    background-color: {p['primary']};
    border-color: {p['primary']};
    color: #FFFFFF;
}}
QPushButton[class="letterChip"][mastered="true"] {{
    border: 2px solid {p['teal']};
}}

QPushButton[class="vowelTile"] {{
    background-color: {p['soft']};
    border: 1px solid {p['border']};
    border-radius: 12px;
    padding: 8px 10px;
    color: {p['text']};
}}
QPushButton[class="vowelTile"]:hover {{
    background-color: {p['teal_soft']};
    border-color: {p['teal']};
}}

QPushButton[class="quizOption"] {{
    background-color: {p['soft']};
    border: 2px solid {p['border']};
    border-radius: 14px;
    padding: 10px;
    color: {p['text']};
    font-weight: 600;
}}
QPushButton[class="quizOption"]:hover {{ border-color: {p['primary']}; }}
QPushButton[class="quizOption"][state="correct"] {{
    background-color: {p['teal_soft']};
    border-color: {p['teal']};
}}
QPushButton[class="quizOption"][state="wrong"] {{
    background-color: {p['wrong_bg']};
    border-color: {p['wrong_border']};
}}

QComboBox, QLineEdit, QPlainTextEdit {{
    background-color: {p['surface']};
    border: 1px solid {p['border_strong']};
    border-radius: 9px;
    padding: 6px 10px;
    color: {p['text']};
}}
QComboBox:focus, QLineEdit:focus {{ border-color: {p['primary']}; }}
QComboBox QAbstractItemView {{
    background-color: {p['surface']};
    color: {p['text']};
    selection-background-color: {p['primary']};
    selection-color: #FFFFFF;
}}

QCheckBox {{ color: {p['text']}; spacing: 6px; }}
QTabWidget::pane {{
    border: 1px solid {p['border']};
    border-radius: 12px;
    background-color: {p['surface']};
    padding: 6px;
}}
QTabBar::tab {{
    background-color: {p['pill_bg']};
    color: {p['nav_text']};
    border-radius: 9px;
    padding: 7px 14px;
    margin-right: 4px;
    font-weight: 600;
}}
QTabBar::tab:selected {{
    background-color: {p['primary']};
    color: #FFFFFF;
}}

QListWidget {{
    background-color: {p['soft']};
    border: 1px solid {p['border']};
    border-radius: 12px;
    padding: 4px;
    color: {p['text']};
    outline: none;
}}
QListWidget::item {{
    padding: 7px 8px;
    border-radius: 8px;
    margin: 2px 0px;
    color: {p['text']};
}}
QListWidget::item:hover {{
    background-color: {p['pill_bg']};
}}
QListWidget::item:selected {{
    background-color: {p['primary']};
    color: #FFFFFF;
    font-weight: 700;
}}

QScrollArea {{ border: none; background: transparent; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}

QProgressBar {{
    background-color: {p['pill_bg']};
    border: none;
    border-radius: 4px;
    height: 7px;
}}
QProgressBar::chunk {{
    background-color: {p['primary']};
    border-radius: 4px;
}}
"""


QSS_THEME = get_stylesheet("warm")
