# Bayan (بَيَان) v9.0.0 · Figma-UI · Alfiyya-Lyrik-Karussell, Live-Editor & Rezitations-/Auto-Tipp-Studio

Ein modernes, im **Figma-UI-Design** gestaltetes **Python-Qt6-Desktop-Programm (PySide6)** zum **Arabischlernen (Stufe 1 · Stufe 2 · Stufe B · Stufe C)** mit **3.150 vorinstallierten menschlich klingenden neuronalen arabischen MP3-Aussprachen (`ar-SA-HamedNeural`)** — funktioniert auf Windows, macOS und Linux **sofort 100 % offline ohne Download und ohne Roboter-Stimme**!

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

## Alle 8 Module + Rezitations-Studio (100 % Lokal & Offline nutzbar)
1. **Laute & Artikulation (Stufe 1)**: Alle 28 Buchstaben, Mundraum-Diagramm, 4 Formen, Kurz- & Langvokale, Nachzeichen-Feld.
2. **Großbild-Karussell**: 84 illustrierte Karten mit Aussage, menschlicher Neural-Aussprache (normal & `0,65×`) & Offline-Mikrofonaufnahme.
3. **Wortpaare & Gruppen**: Buchstaben-, Positions-, Vokal- und 12 Minimalpaar-Filter.
4. **Üben & Quiz**: Hör-, Bilder-, Positions- und Minimalpaar-Quiz.
5. **Template & ZIP**: Eigene Bilder/Audios laden, Wörter ergänzen & ZIP-Updates.
6. **Stufe 2 — 100 animierte Comic-Dialoge & 100 berühmte Sprüche**: 6-Satz-Dialoge mit 2 animierten Figuren, Schreiben, Lückentext & 100-%-Check.
7. **Stufe B — Langsame Grammatik mit Mindmap & 30 Mullah-Nasreddin-Anekdoten (`جُحَا`)**: Animierte Nasreddin- & Esel-Bühne, 6 progressive Grammatik-Lektionen **mit interaktiver Grammatik-Mindmap**, 30 vokalisierte Anekdoten, 90 Grammatik-Übungen & 100-%-Check (`0 / 30 ✓`).
8. **Stufe C — *Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik* (Modernisiert in v9.0.0)**:
   - **Themen-Lyrik-Karussell (`A · Lyrik-Karussell`)**: Alle **134 Alfiyya-Verse** im Karussell durchblättern — umschaltbar zwischen **📖 Kapitel**, **📚 Thema-Karussell (Teil 1–12)** und **🌍 Alle 134 Verse** (auch per Pfeiltasten `←`/`→`), mit integriertem **Auto-Tippen** und **Alle-134-Verse-Training** (`0 / 134 Verse ✓` dauerhaft gespeichert).
   - **Live-Bearbeitung von Übersetzungen & Ibn-ʿAqīl-Interpretationen**: Jede Alfiyya-Übersetzung/Umschrift (Tab A) sowie alle 7 Abschnitte des *Sharḥ Ibn ʿAqīl* (Tab B) lassen sich **direkt live bearbeiten, speichern (`app/data/levelc_custom_edits.json`, bleibt auch nach ZIP-Updates erhalten!)** oder jederzeit auf das Original zurücksetzen — inkl. Live-Sync mit der Mindmap.
   - **Interaktive Grammatik-Mindmaps (`C · Mindmap`)**: 68 Kapitel-Mindmaps + 12-Teile-Gesamt-Mindmap (906 klickbare Knoten).
   - **Kombinierte Animationsbühne** (**✨ Kombi**, **🏛 Majlis**, **🧩 Iʿrāb-Bausteine**), **136 klassische *Schawāhid***, **68 Vers-Lücken** & **136 *Iʿrāb*-Aufgaben** (`0 / 68 ✓`).
- **🎙 Rezitations- & Computer-Auto-Tipp-Studio (Neu in v9.0.0)**: Eigenes Menüfenster über *Ansicht → 🎙 Rezitations- & Auto-Tipp-Studio…* (`Ctrl+R`) oder den `🎙`-Button oben: Rezitiert Texte & Lyrik aus **Stufe C (Alfiyya)**, **Stufe B (Nasreddin)**, **Stufe 2 (Comics)** oder **eigenem Text** und tippt jeden Satz **langsam unter dem Text in Computerschrift (`▌`) automatisch Zeichen für Zeichen** ein — mit Temporegler (`40–260 ms`), paralleler Umschrift, **live aufleuchtender arabischer PC-Tastatur** und **Selbst-Mittippen-Eingabefeld** mit Sofort-Feedback!
- **Figma-UI-Designsystem (3 Themes)**: **Figma Editorial (Hell)**, **Figma Studio (Dunkel)** und **Figma Oase (Smaragd)** + **3.150 vorinstallierte menschliche Neural-MP3s** (`ar-SA-HamedNeural`) 100 % lokal.

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 9.0.0
python3 update_from_zip.py dist/bayan-arabic-v9.0.0.zip
```
