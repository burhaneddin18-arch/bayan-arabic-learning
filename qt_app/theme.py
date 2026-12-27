"""
Figma-Inspired Modern Multi-Theme Qt StyleSheet (QSS) for Bayan v9.0.0 Desktop:
  - warm  : Figma Editorial Light (crisp alabaster canvas, pure white cards, hairline borders, amber/indigo accents)
  - dark  : Figma Studio Dark (obsidian #0D1117 canvas, #161B22 elevated cards, glowing accents)
  - oasis : Figma Emerald Oasis (clean mint canvas, emerald & sapphire accents)
"""

from __future__ import annotations


THEMES: dict[str, dict[str, str]] = {
    "warm": {
        "bg": "#F5F4F0",
        "surface": "#FFFFFF",
        "soft": "#F1EFE9",
        "pill_bg": "#ECEAE2",
        "border": "#E4E1D8",
        "border_strong": "#D2CEC2",
        "text": "#18181B",
        "muted": "#64646E",
        "nav_text": "#52525B",
        "primary": "#C2590A",
        "primary_hover": "#9A3412",
        "primary_soft": "#FFF6ED",
        "primary_border": "#F5D0A9",
        "teal": "#0D9488",
        "teal_hover": "#0F766E",
        "teal_soft": "#ECFDF9",
        "teal_border": "#B8EAE0",
        "indigo": "#4F46E5",
        "indigo_hover": "#4338CA",
        "indigo_soft": "#EEF2FF",
        "indigo_border": "#C7D2FE",
        "blue": "#2563EB",
        "blue_hover": "#1D4ED8",
        "pill_active_bg": "#18181B",
        "pill_active_fg": "#FFFFFF",
        "wrong_bg": "#FEF2F2",
        "wrong_border": "#DC2626",
        "menu_hover": "#ECEAE2",
        "scroll_thumb": "#CFCBC0",
        "scroll_hover": "#ABA596",
        "term_bg": "#111827",
        "term_border": "#374151",
        "term_fg": "#F9FAFB",
    },
    "dark": {
        "bg": "#0D1117",
        "surface": "#161B22",
        "soft": "#1C2330",
        "pill_bg": "#0B0F15",
        "border": "#2B3240",
        "border_strong": "#3E4758",
        "text": "#F3F4F6",
        "muted": "#9CA3AF",
        "nav_text": "#D1D5DB",
        "primary": "#F59E0B",
        "primary_hover": "#D97706",
        "primary_soft": "#281D0F",
        "primary_border": "#78490F",
        "teal": "#14B8A6",
        "teal_hover": "#0D9488",
        "teal_soft": "#102929",
        "teal_border": "#155E58",
        "indigo": "#6366F1",
        "indigo_hover": "#4F46E5",
        "indigo_soft": "#1E1F3B",
        "indigo_border": "#4338CA",
        "blue": "#3B82F6",
        "blue_hover": "#2563EB",
        "pill_active_bg": "#F59E0B",
        "pill_active_fg": "#0D1117",
        "wrong_bg": "#3B151A",
        "wrong_border": "#F87171",
        "menu_hover": "#232B38",
        "scroll_thumb": "#374151",
        "scroll_hover": "#4B5563",
        "term_bg": "#090D13",
        "term_border": "#30363D",
        "term_fg": "#F8FAFC",
    },
    "oasis": {
        "bg": "#F3F8F7",
        "surface": "#FFFFFF",
        "soft": "#E9F2F0",
        "pill_bg": "#DFECE9",
        "border": "#CFE2DE",
        "border_strong": "#AFCAC4",
        "text": "#0F172A",
        "muted": "#475569",
        "nav_text": "#334155",
        "primary": "#0F766E",
        "primary_hover": "#115E59",
        "primary_soft": "#EAF7F4",
        "primary_border": "#B7E3DA",
        "teal": "#2563EB",
        "teal_hover": "#1D4ED8",
        "teal_soft": "#EFF6FF",
        "teal_border": "#BFDBFE",
        "indigo": "#4F46E5",
        "indigo_hover": "#4338CA",
        "indigo_soft": "#EEF2FF",
        "indigo_border": "#C7D2FE",
        "blue": "#2563EB",
        "blue_hover": "#1D4ED8",
        "pill_active_bg": "#0F766E",
        "pill_active_fg": "#FFFFFF",
        "wrong_bg": "#FEF2F2",
        "wrong_border": "#DC2626",
        "menu_hover": "#DFECE9",
        "scroll_thumb": "#B7CFC9",
        "scroll_hover": "#8FB2AA",
        "term_bg": "#0F172A",
        "term_border": "#334155",
        "term_fg": "#F8FAFC",
    },
}


def get_stylesheet(theme_name: str = "warm") -> str:
    p = THEMES.get(theme_name, THEMES["warm"])
    return f"""
QMainWindow, QWidget#CentralRoot, QDialog {{
    background-color: {p['bg']};
    color: {p['text']};
    font-family: "Inter", "Noto Sans", "Segoe UI", "Ubuntu", sans-serif;
    font-size: 13px;
}}

/* ==================== FIGMA TOP MENU BAR ==================== */
QMenuBar {{
    background-color: {p['surface']};
    color: {p['text']};
    border-bottom: 1px solid {p['border']};
    padding: 5px 12px;
    font-weight: 600;
    font-size: 12px;
}}
QMenuBar::item {{
    background: transparent;
    padding: 5px 11px;
    border-radius: 8px;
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
    border-radius: 12px;
    padding: 6px;
}}
QMenu::item {{
    padding: 7px 24px 7px 14px;
    border-radius: 8px;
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
    padding: 2px 8px;
}}

/* ==================== FIGMA TOP NAVIGATION BAR ==================== */
QFrame#TopBar {{
    background-color: {p['surface']};
    border-bottom: 1px solid {p['border']};
}}

QLabel#BrandGlyph {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {p['primary']}, stop:1 {p['indigo']});
    color: #FFFFFF;
    border-radius: 12px;
    padding: 5px 13px;
    font-family: "Amiri", "Noto Naskh Arabic", serif;
    font-size: 20px;
    font-weight: 700;
}}

QLabel#BrandTitle {{
    font-size: 14px;
    font-weight: 800;
    color: {p['text']};
    letter-spacing: -0.2px;
}}

QLabel#BrandSub {{
    font-size: 11px;
    color: {p['muted']};
}}

QFrame#NavPillBar {{
    background-color: {p['pill_bg']};
    border: 1px solid {p['border']};
    border-radius: 14px;
    padding: 3px;
}}

QPushButton[class="navTab"] {{
    background: transparent;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 5px 6px;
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
    border: 1px solid {p['border_strong']};
    font-weight: 700;
}}

/* ==================== FIGMA SURFACES & CARDS ==================== */
QFrame[class="card"] {{
    background-color: {p['surface']};
    border: 1px solid {p['border']};
    border-radius: 16px;
}}

QFrame[class="carouselHero"] {{
    background-color: {p['surface']};
    border: 1.5px solid {p['border_strong']};
    border-radius: 20px;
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

QFrame[class="editBox"] {{
    background-color: {p['indigo_soft']};
    border: 1.5px solid {p['indigo_border']};
    border-radius: 16px;
}}

QFrame[class="terminalBox"] {{
    background-color: {p['term_bg']};
    border: 1.5px solid {p['term_border']};
    border-radius: 16px;
}}

/* ==================== TYPOGRAPHY & BADGES ==================== */
QLabel {{ color: {p['text']}; }}
QLabel[class="h1"] {{ font-size: 22px; font-weight: 800; color: {p['text']}; }}
QLabel[class="h2"] {{ font-size: 15px; font-weight: 700; color: {p['text']}; }}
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
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}}

QLabel[class="badgeTeal"] {{
    background-color: {p['teal_soft']};
    color: {p['teal']};
    border: 1px solid {p['teal_border']};
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}}

QLabel[class="badgeIndigo"] {{
    background-color: {p['indigo_soft']};
    color: {p['indigo']};
    border: 1px solid {p['indigo_border']};
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 700;
}}

QLabel[class="badgeNeutral"] {{
    background-color: {p['pill_bg']};
    color: {p['nav_text']};
    border: 1px solid {p['border']};
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 600;
}}

/* ==================== FIGMA BUTTONS ==================== */
QPushButton[class="primaryBtn"] {{
    background-color: {p['primary']};
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 700;
}}
QPushButton[class="primaryBtn"]:hover {{ background-color: {p['primary_hover']}; }}
QPushButton[class="primaryBtn"]:disabled {{ background-color: {p['border_strong']}; color: {p['muted']}; }}

QPushButton[class="indigoBtn"] {{
    background-color: {p['indigo']};
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 700;
}}
QPushButton[class="indigoBtn"]:hover {{ background-color: {p['indigo_hover']}; }}
QPushButton[class="indigoBtn"]:disabled {{ background-color: {p['border_strong']}; color: {p['muted']}; }}

QPushButton[class="tealBtn"] {{
    background-color: {p['teal']};
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 700;
}}
QPushButton[class="tealBtn"]:hover {{ background-color: {p['teal_hover']}; }}
QPushButton[class="tealBtn"]:disabled {{ background-color: {p['border_strong']}; color: {p['muted']}; }}

QPushButton[class="blueBtn"] {{
    background-color: {p['blue']};
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    padding: 7px 14px;
    font-weight: 700;
}}
QPushButton[class="blueBtn"]:hover {{ background-color: {p['blue_hover']}; }}
QPushButton[class="blueBtn"][recording="true"] {{ background-color: #DC2626; }}

QPushButton[class="secondaryBtn"] {{
    background-color: {p['surface']};
    color: {p['text']};
    border: 1px solid {p['border_strong']};
    border-radius: 10px;
    padding: 6px 12px;
    font-weight: 600;
}}
QPushButton[class="secondaryBtn"]:hover {{ background-color: {p['soft']}; border-color: {p['primary']}; }}
QPushButton[class="secondaryBtn"]:disabled {{ color: {p['muted']}; border-color: {p['border']}; }}

QPushButton[class="pillBtn"] {{
    background-color: {p['surface']};
    color: {p['nav_text']};
    border: 1px solid {p['border']};
    border-radius: 12px;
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

QFrame[class="bigLetterTile"] {{
    background-color: {p['surface']};
    border: 1.5px solid {p['border']};
    border-radius: 18px;
}}
QFrame[class="bigLetterTile"][hovered="true"] {{
    background-color: {p['indigo_soft']};
    border: 2px solid {p['indigo']};
}}
QFrame[class="bigLetterTile"][active="true"] {{
    background-color: {p['primary_soft']};
    border: 2px solid {p['primary']};
}}
QFrame[class="bigLetterTile"][mastered="true"] {{
    border: 2px solid {p['teal']};
}}

QFrame[class="filmCard"] {{
    background-color: {p['surface']};
    border: 1px solid {p['border']};
    border-radius: 12px;
}}
QFrame[class="filmCard"][active="true"] {{
    background-color: {p['primary_soft']};
    border: 2px solid {p['primary']};
}}

QPushButton[class="quizOption"] {{
    background-color: {p['soft']};
    border: 1.5px solid {p['border']};
    border-radius: 13px;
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

/* ==================== INPUTS, EDITORS & SLIDERS ==================== */
QComboBox, QLineEdit, QPlainTextEdit, QTextEdit {{
    background-color: {p['surface']};
    border: 1px solid {p['border_strong']};
    border-radius: 10px;
    padding: 7px 11px;
    color: {p['text']};
}}
QComboBox:focus, QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus {{
    border: 1.5px solid {p['indigo']};
}}
QComboBox QAbstractItemView {{
    background-color: {p['surface']};
    color: {p['text']};
    border: 1px solid {p['border_strong']};
    selection-background-color: {p['primary']};
    selection-color: #FFFFFF;
}}

QSlider::groove:horizontal {{
    border: none;
    height: 6px;
    background: {p['pill_bg']};
    border-radius: 3px;
}}
QSlider::sub-page:horizontal {{
    background: {p['indigo']};
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: {p['indigo']};
    border: 2px solid #FFFFFF;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 9px;
}}

QCheckBox {{ color: {p['text']}; spacing: 6px; }}
QTabWidget::pane {{
    border: 1px solid {p['border']};
    border-radius: 14px;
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
    border-radius: 13px;
    padding: 5px;
    color: {p['text']};
    outline: none;
}}
QListWidget::item {{
    padding: 8px 9px;
    border-radius: 9px;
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

/* ==================== SLEEK FIGMA SCROLLBARS ==================== */
QScrollArea {{ border: none; background: transparent; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}

QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 2px 1px;
}}
QScrollBar::handle:vertical {{
    background: {p['scroll_thumb']};
    min-height: 28px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical:hover {{
    background: {p['scroll_hover']};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}

QScrollBar:horizontal {{
    background: transparent;
    height: 8px;
    margin: 1px 2px;
}}
QScrollBar::handle:horizontal {{
    background: {p['scroll_thumb']};
    min-width: 28px;
    border-radius: 4px;
}}
QScrollBar::handle:horizontal:hover {{
    background: {p['scroll_hover']};
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0px; }}

QProgressBar {{
    background-color: {p['pill_bg']};
    border: none;
    border-radius: 4px;
    height: 7px;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {p['primary']}, stop:1 {p['teal']});
    border-radius: 4px;
}}
"""


QSS_THEME = get_stylesheet("warm")
