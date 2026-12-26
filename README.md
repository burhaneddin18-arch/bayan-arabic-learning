# Bayan (بَيَان) v7.0.0 · Arabisch lernen — 100 % Lokal-Audio, Stufe 1, 2, B (Nasreddin) & C (Sharḥ Ibn ʿAqīl · Alfiyyat Ibn Mālik)

Ein modernes, vollständiges **Python-Qt6-Desktop-Programm (PySide6)** zum **Arabischlernen (Stufe 1 · Stufe 2 · Stufe B · Stufe C)** mit **2.931 vorinstallierten lokalen arabischen MP3-Aussprachen** — funktioniert auf Windows, macOS und Linux **sofort 100 % offline ohne Download und ohne externes TTS-Programm**!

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

## Alle 8 Module (100 % Lokal & Offline nutzbar)
1. **Laute & Artikulation (Stufe 1)**: Alle 28 Buchstaben, Mundraum-Diagramm, 4 Formen, Kurz- & Langvokale, Nachzeichen-Feld.
2. **Großbild-Karussell**: 84 illustrierte Karten mit Aussage, lokaler Aussprache (normal & `0,65×`) & Offline-Mikrofonaufnahme.
3. **Wortpaare & Gruppen**: Buchstaben-, Positions-, Vokal- und 12 Minimalpaar-Filter.
4. **Üben & Quiz**: Hör-, Bilder-, Positions- und Minimalpaar-Quiz.
5. **Template & ZIP**: Eigene Bilder/Audios laden, Wörter ergänzen & ZIP-Updates.
6. **Stufe 2 — 100 animierte Comic-Dialoge & 100 berühmte Sprüche**: 6-Satz-Dialoge mit 2 animierten Figuren, Schreiben, Lückentext & 100-%-Check.
7. **Stufe B — Langsame Grammatik & 30 Mullah-Nasreddin-Anekdoten (`جُحَا`)**: Animierte Nasreddin- & Esel-Bühne, 6 progressive Grammatik-Lektionen, 30 vokalisierte Anekdoten, 90 Grammatik-Übungen & 100-%-Check (`0 / 30 ✓`).
8. **Stufe C — Klassische Grammatik, Iʿrāb & Lyrik: *Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik* (NEU in v7.0.0)**:
   - **Gesamtes Buch themenweise in 12 Hauptteilen & 68 Kapiteln** — komplett von *Al-Kalām* (Teil 1) über *Nawāsikh*, *Fāʿil*, *5 Objekte*, *Iḍāfa*, *Tawābiʿ*, *Vokativ*, *Diptota* und *Verb-Modi* bis zu *Aṣ-Ṣarf* (*Al-Mīzān aṣ-Ṣarfī*, *Iʿlāl* & *Al-Idghām*, Teil 12).
   - **Kombinierte interaktive Animationsbühne** (`IbnAqilAnimationWidget`) mit 3 umschaltbaren Modi (**✨ Kombi**, **🏛 Gelehrten-Majlis** mit Ibn Mālik & Ibn ʿAqīl, **🧩 Iʿrāb-Bausteine** mit farbcodierten Satzgliedern & aufleuchtenden Kasuszeichen `ـُ / ـَ / ـِ / ـْ`).
   - **134 authentische, vollständig vokalisierte Rajaz-Verse** aus der *Alfiyyat Ibn Mālik*, **136 klassische *Schawāhid*-Beispiele**, strukturierte zweisprachige Ibn-ʿAqīl-Kommentare (DE + AR RTL), **68 Vers-Lückenübungen**, **136 *Iʿrāb*-Aufgaben** & **100-%-Meisterungs-Check** (`0 / 68 ✓`).
- **Vorinstalliertes 100-%-Lokal-Sprachpaket (`static/media/audio/bundled/`)**: **2.931 kompakte MP3-Dateien** (~24,3 MB) für alle 4 Stufen direkt im Paket — **kein Download nötig!**
- **Obere Menüleiste (`Datei · Einstellungen · Ansicht · Hilfe`)**: Direktes **ZIP-Update (`Ctrl+U`)**, Einstellungen (`Ctrl+,`) & 3 moderne Designs (**Warm Editorial Hell**, **Modern Slate Dunkel**, **Oase**).

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 7.0.0
python3 update_from_zip.py dist/bayan-arabic-v7.0.0.zip
```
