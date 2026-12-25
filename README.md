# Bayan (بَيَان) v4.0.0 · Arabisch lernen — Offline-First Python Qt6 Desktop-Programm

Ein vollständiges, modernes **Python-Qt6-Desktop-Programm (PySide6)** zum **Arabischlernen (Stufe 1 & Stufe 2)** — **100 % Offline-First** (kein Netzwerk und kein Server erforderlich), mit **Installer** und **sicherem ZIP-Updater**. Netzwerkfunktionen (URL-Downloads, Online-TTS, optionaler Web-Server) sind standardmäßig **AUS** und nur bei Bedarf zuschaltbar.

## Installation & Start

### Linux / macOS
```bash
./install.sh                  # Installiert PySide6 (Offline-First) + Start-Skript
./start_bayan.sh              # Startet die native Qt6-Desktop-App
```

### Windows
Doppelklick auf `install.bat`, danach `start_bayan.bat`.

### Startoptionen
```bash
python3 run.py                # Standard: Native Python Qt6 Desktop-App (Offline-Modus)
python3 run.py --lang ar      # Startet direkt auf Arabisch (RTL)
python3 run.py --with-network # Aktiviert optionale Netzwerk-Funktionen
python3 run.py --web          # Optionaler Web-Server (Port 8000, benötigt --with-network)
```

## Alle 6 Module (100 % Offline nutzbar)
1. **Artikulation & Schreiben (Stufe 1)**: Alle 28 Buchstaben, anatomisches Mundraum-SVG, 4 Formen, Kurz- & Langvokale, Offline-Arabisch-TTS (`espeak-ng`) und interaktives Nachzeichen-Feld.
2. **Großbild-Karussell (Hören · Sehen · Sprechen)**: 84 illustrierte Karten mit Buchstabe, Aussage, Offline-Audio (normal & `0,65×`), Vollbild-Vorschau, Filmstrip und Offline-Mikrofonaufnahme zum Selbstvergleich.
3. **Wortpaare & Gruppen**: Mehrfachauswahl von Buchstaben, Positionen, Vokalen und 12 Minimal-/Vokalpaaren.
4. **Üben & Quiz**: Hör- & Bilder-Quiz, Buchstaben-Position und Kurz/Lang-Minimalpaare mit gespeichertem Fortschritt.
5. **Template, Medien & ZIP-Update**:
   - **Offline**: Bilder & Audios aus lokalen Dateien wählen, direkt per Mikrofon ins Template aufnehmen, Wörter ergänzen, JSON exportieren/importieren, **lokales `.zip`-Update installieren**, Release-`.zip` erstellen und Backups mit 1 Klick wiederherstellen.
   - **Optional (Netzwerk: AN)**: Bild/Audio/Update-ZIP per URL laden oder optionalen Web-Server starten.
6. **Stufe 2 — 100 Geschichten, Animationen & Lückentext (NEU in v4.0.0)**:
   - **100 vollständig vokalisierte arabische Kurzgeschichten** aus 10 modernen Alltagsthemen (Morgen, Familie, Lernen, Markt & Café, Natur, Tiere, Stadt & Reisen, Technik, Sport & Gesundheit, Kultur & Weisheiten).
   - **10 kleine Offline-Qt6-Animationen** mit reaktivem Audio-Equalizer passend zu jedem Thema.
   - **4-Schritte-Lernsystem pro Geschichte**:
     - **A · Animation & Wörter**: Wiederholt bekannte Wörter aus **Stufe 1** und führt **moderne, viel gebrauchte Wörter** mit Klick-Audio ein.
     - **B · Hören & Lesen**: Satz-für-Satz- & Komplett-Vorlesen, ein-/ausblendbare Umschrift & Übersetzung sowie Offline-Nachsprech-Aufnahme.
     - **C · Schreiben**: Kalligrafie-Nachzeichen-Feld für ganze Wörter plus Diktat & anklickbare arabische Buchstaben-Bausteine (auch ohne arabische Tastatur).
     - **D · Lückentext & 100-%-Verständnis-Check**: Interaktive Lückentexte (Auswahl oder direkte Eingabe) + 2 Verständnisfragen zum Text mit gespeichertem **100 % Verstanden ✓**-Fortschritt (`0 / 100 ✓`).

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 4.0.0
python3 update_from_zip.py dist/bayan-arabic-v4.0.0.zip
python3 update_from_zip.py --list-backups
```
