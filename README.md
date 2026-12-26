# Bayan (بَيَان) v5.0.0 · Arabisch lernen — Modernes Python-Qt6-Lernprogramm

Ein modernes, vollständiges **Python-Qt6-Desktop-Programm (PySide6)** zum **Arabischlernen (Stufe 1 & Stufe 2)** — **Offline-First**, mit **animierten Comic-Dialogen**, **100 berühmten arabischen Sprüchen**, **Hugging Face Neural-Stimme (`facebook/mms-tts-ara`)**, **oberer Menüleiste für Einstellungen & ZIP-Updates** sowie **3 modernen Designs (Warm Editorial Hell, Modern Slate Dunkel, Oase)**.

## Installation & Start

### Linux / macOS
```bash
./install.sh                  # Installiert PySide6 (Offline-First) + Start-Skript
./start_bayan.sh              # Startet die moderne Qt6-Desktop-App
```

### Windows
Doppelklick auf `install.bat`, danach `start_bayan.bat`.

### Startoptionen
```bash
python3 run.py                # Standard: Native Python Qt6 Desktop-App
python3 run.py --lang ar      # Startet direkt auf Arabisch (RTL)
python3 run.py --with-network # Aktiviert optionale Netzwerk-Funktionen (z. B. Hugging Face API)
python3 run.py --web          # Optionaler Web-Server (Port 8000)
```

## Neu in v5.0.0
- **Animierte Comic-Bühne & 100 längere einfache Dialoge**: Zwei ausdrucksstarke Comic-Figuren pro Thema mit blinzelnden Augen, Handgesten, Live-Lippenbewegung und Sprechblasen über 6 einfache Gesprächszüge.
- **100 berühmte arabische Sprüche & Weisheiten**: Jeder Comic-Dialog bindet ein echtes, vollständig vokalisiertes arabisches Sprichwort ein — mit deutscher Bedeutung und eigener Vorlese-Karte.
- **Hugging Face Digitale Stimme & Audio-Engine (`facebook/mms-tts-ara`)**:
  - **Hugging Face Inference API** (ohne Zusatzpakete, speichert erzeugtes Audio dauerhaft im lokalen Offline-Cache `app/data/tts_cache/`).
  - **Hugging Face Lokal** (`facebook/mms-tts-ara` per 1-Klick-Download im Einstellungs-Menü — danach 100 % offline!).
  - **Automatische Offline-Fallbacks**: `espeak-ng`, Windows SAPI (`System.Speech`), macOS `say` (`Majed`) sowie Live-Audio-Diagnose & Test-Button.
- **Obere Menüleiste (`Datei · Einstellungen · Ansicht · Hilfe`) & Modernes Design**:
  - Direktes **ZIP-Update** über `Datei → Aus ZIP-Datei aktualisieren…` (`Ctrl+U`) mit automatischem Backup und Erhalt von Fortschritt, Einstellungen und Audio-Cache.
  - Zentrale **Einstellungen (`Ctrl+,`)** für Stimme/Hugging Face, Sprechtempo, Lautstärke, Design (**Warm Editorial Hell**, **Modern Slate Dunkel**, **Oase**), Sprache (**DE ↔ عربي RTL**) und ZIP-Updates.

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 5.0.0
python3 update_from_zip.py dist/bayan-arabic-v5.0.0.zip
python3 update_from_zip.py --list-backups
```
