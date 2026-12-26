# Bayan (بَيَان) v6.0.0 · Arabisch lernen — 100 % Lokal-Audio, Stufe 1, Stufe 2 & Stufe B (Mullah Nasreddin)

Ein modernes, vollständiges **Python-Qt6-Desktop-Programm (PySide6)** zum **Arabischlernen (Stufe 1 · Stufe 2 · Stufe B)** mit **2.091 vorinstallierten lokalen arabischen MP3-Aussprachen** — funktioniert auf Windows, macOS und Linux **sofort 100 % offline ohne Download und ohne externes TTS-Programm**!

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
python3 run.py                # Standard: Native Python Qt6 Desktop-App (100 % Offline)
python3 run.py --lang ar      # Startet direkt auf Arabisch (RTL)
python3 run.py --with-network # Optional: Netzwerk-Funktionen aktivieren
python3 run.py --web          # Optionaler Web-Server (Port 8000)
```

## Alle 7 Module (100 % Lokal & Offline nutzbar)
1. **Laute & Artikulation (Stufe 1)**: Alle 28 Buchstaben, Mundraum-Diagramm, 4 Formen, Kurz- & Langvokale, Nachzeichen-Feld.
2. **Großbild-Karussell**: 84 illustrierte Karten mit Aussage, lokaler Aussprache (normal & `0,65×`) & Offline-Mikrofonaufnahme.
3. **Wortpaare & Gruppen**: Buchstaben-, Positions-, Vokal- und 12 Minimalpaar-Filter.
4. **Üben & Quiz**: Hör-, Bilder-, Positions- und Minimalpaar-Quiz.
5. **Template & ZIP**: Eigene Bilder/Audios laden, Wörter ergänzen & ZIP-Updates.
6. **Stufe 2 — 100 animierte Comic-Dialoge & 100 berühmte Sprüche**: 6-Satz-Dialoge mit 2 animierten Figuren, Schreiben, Lückentext & 100-%-Check.
7. **Stufe B — Langsame Grammatik & 30 Mullah-Nasreddin-Anekdoten (NEU in v6.0.0)**:
   - **Animierte Mullah-Nasreddin-Bühne** (`NasreddinAnimationWidget`) mit Mullah Nasreddin (Turban, Bart, Lippenbewegung), seinem treuen Esel und 10 passenden Szenen-Requisiten.
   - **6 schrittweise Grammatik-Lektionen** (Nominalsatz & Adjektive, Verbalsatz & Vergangenheit, Gegenwart/Zukunft/Verneinung, Präpositionen & Idafa, Dual/Plural/Fragewörter, Nebensätze/Bedingung/Komparativ) mit klaren Merkregeln & hörbaren Beispielen.
   - **30 klassische, vollständig vokalisierte Mullah-Nasreddin-Anekdoten**, **90 interaktive Grammatik-Übungen**, Lückentexte & **100-%-Verständnis-Check** (`0 / 30 ✓`).
- **Vorinstalliertes 100-%-Lokal-Sprachpaket (`static/media/audio/bundled/`)**: 2.091 kompakte MP3-Dateien für alle Stufen direkt im Paket — **kein Download nötig!**
- **Obere Menüleiste (`Datei · Einstellungen · Ansicht · Hilfe`)**: Direktes **ZIP-Update (`Ctrl+U`)**, Einstellungen (`Ctrl+,`) & 3 moderne Designs (**Warm Editorial Hell**, **Modern Slate Dunkel**, **Oase**).

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 6.0.0
python3 update_from_zip.py dist/bayan-arabic-v6.0.0.zip
```
