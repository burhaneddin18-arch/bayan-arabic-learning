# Bayan (بَيَان) v8.0.0 · Arabisch lernen — Menschliche Neural-Stimme (100 % Lokal), Grammatik-Mindmaps & Ausführlicher Sharḥ Ibn ʿAqīl

Ein modernes, vollständiges **Python-Qt6-Desktop-Programm (PySide6)** zum **Arabischlernen (Stufe 1 · Stufe 2 · Stufe B · Stufe C)** mit **über 3.100 vorinstallierten menschlich klingenden neuronalen arabischen MP3-Aussprachen (`ar-SA-HamedNeural`)** — funktioniert auf Windows, macOS und Linux **sofort 100 % offline ohne Download und ohne Roboter-Stimme**!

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
2. **Großbild-Karussell**: 84 illustrierte Karten mit Aussage, menschlicher Neural-Aussprache (normal & `0,65×`) & Offline-Mikrofonaufnahme.
3. **Wortpaare & Gruppen**: Buchstaben-, Positions-, Vokal- und 12 Minimalpaar-Filter.
4. **Üben & Quiz**: Hör-, Bilder-, Positions- und Minimalpaar-Quiz.
5. **Template & ZIP**: Eigene Bilder/Audios laden, Wörter ergänzen & ZIP-Updates.
6. **Stufe 2 — 100 animierte Comic-Dialoge & 100 berühmte Sprüche**: 6-Satz-Dialoge mit 2 animierten Figuren, Schreiben, Lückentext & 100-%-Check.
7. **Stufe B — Langsame Grammatik mit Mindmap & 30 Mullah-Nasreddin-Anekdoten (`جُحَا`)**: Animierte Nasreddin- & Esel-Bühne, 6 progressive Grammatik-Lektionen **mit interaktiver Grammatik-Mindmap**, 30 vokalisierte Anekdoten, 90 Grammatik-Übungen & 100-%-Check (`0 / 30 ✓`).
8. **Stufe C — Klassische Grammatik, Iʿrāb & Lyrik: *Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik* (Ausgebaut in v8.0.0)**:
   - **Gesamtes Buch themenweise in 12 Hauptteilen & 68 Kapiteln** — komplett von *Al-Kalām* (Teil 1) bis *Aṣ-Ṣarf / Al-Idghām* (Teil 12).
   - **Ausführliche, tiefgehende Ibn-ʿAqīl-Interpretationen (7 Abschnitte pro Kapitel)**: Haupt-Erläuterung, **Vers-für-Vers-Auslegung**, grammatische Tiefenanalyse & System-Zusammenhang, goldene Merkregel, häufige Stolperfallen & Lese-Tipps, **schrittweise klassische *Iʿrāb*-Musteranalyse**, Fachbegriffe und **136 klassische *Schawāhid*-Beispiele**.
   - **Interaktive Grammatik-Mindmaps (`C · Mindmap`)**: Vollbild-Mindmap für jedes der 68 Kapitel (5 farbcodierte Äste, 906 klickbare Knoten mit Detail-Inspektor & Sprachausgabe) **plus umschaltbare 12-Teile-Gesamt-Mindmap des gesamten Buches**!
   - **Kombinierte Animationsbühne** (**✨ Kombi**, **🏛 Majlis**, **🧩 Iʿrāb-Bausteine**), **134 vokalisierte Alfiyya-Verse**, **68 Vers-Lücken**, **136 *Iʿrāb*-Aufgaben** & **100-%-Check** (`0 / 68 ✓`).
- **Menschliche Neural-Stimme 100 % lokal vorinstalliert (`static/media/audio/bundled/`)**: Über 3.100 natürliche arabische MP3s (`ar-SA-HamedNeural`) direkt im Paket — **kein Download nötig!**
- **Obere Menüleiste (`Datei · Einstellungen · Ansicht · Hilfe`)**: Direktes **ZIP-Update (`Ctrl+U`)**, Einstellungen (`Ctrl+,`) & 3 moderne Designs (**Warm Editorial Hell**, **Modern Slate Dunkel**, **Oase**).

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 8.0.0
python3 update_from_zip.py dist/bayan-arabic-v8.0.0.zip
```
