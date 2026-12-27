# Bayan (بَيَان) v10.0.0 · Großes Buchstaben-Tablo, Kreis-Vorschau, Echte Fotos & Figma-UI

Ein modernes, im **Figma-UI-Design** gestaltetes **Python-Qt6-Desktop-Programm (PySide6)** zum **Arabischlernen (Stufe 1 · Stufe 2 · Stufe B · Stufe C)** mit **3.164 vorinstallierten menschlich klingenden neuronalen arabischen MP3-Aussprachen (`ar-SA-HamedNeural`)** und **91 echten passenden Internet-Fotos (lokal eingebettet + live nachladbar)**!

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

## Alle 8 Module + Rezitations-Studio
1. **Stufe 1 — Großes Buchstaben-Tablo & Kreis-Vorschau (Neu in v10.0.0)**:
   - **Großes 7×4 Buchstaben-Tablo** mit allen 28 arabischen Buchstaben in großer Kalligrafie (`Amiri`).
   - **Maus-Hover-Kreis (`im Kreis`)**: Beim Darüberfahren mit der Maus erscheint sofort eine schwebende Kreis-Vorschau mit dem Buchstaben in der Mitte und **Anfang · Mitte · Ende (Schreibweise + Beispielwort)** kreisförmig drumherum!
   - **Direkt-Klick → Großbild-Karussell**: Ein Klick auf jeden Buchstaben öffnet direkt das große Bilder-Karussell — **zuerst alle Kurzvokale, dann alle Langvokale**, mit **automatischer Aussprache (Auto-Sound)** & Klick aufs Bild zum Nachhören (`🗣️`-Symbol öffnet jederzeit Mundraum-Diagramm & Nachzeichnen).
2. **Großbild-Karussell mit 91 echten Internet-Fotos**: Alle **91 Lernkarten** (für jeden der 28 Buchstaben garantiert sowohl **Kurzvokal**- als auch **Langvokal**-Bilder!) nutzen echte, thematisch passende Fotos (vorinstalliert + Button **`🌐 Bild aus Internet`** zum Live-Nachladen von Wikipedia/Wikimedia Commons), Kurzvokal→Langvokal-Leiste, Auto-Sound & Mikrofonaufnahme.
3. **Wortpaare & Gruppen**: Buchstaben-, Positions-, Vokal- und 12 Minimalpaar-Filter.
4. **Üben & Quiz**: Hör-, Bilder-, Positions- und Minimalpaar-Quiz.
5. **Template & ZIP**: Eigene Bilder/Audios laden, Wörter ergänzen & ZIP-Updates.
6. **Stufe 2 — 100 animierte Comic-Dialoge & 100 berühmte Sprüche**: 6-Satz-Dialoge mit 2 animierten Figuren, Schreiben, Lückentext & 100-%-Check.
7. **Stufe B — Langsame Grammatik mit Mindmap & 30 Mullah-Nasreddin-Anekdoten (`جُحَا`)**: Animierte Nasreddin- & Esel-Bühne, 6 progressive Grammatik-Lektionen mit Mindmap, 30 Anekdoten, 90 Grammatik-Übungen & 100-%-Check (`0 / 30 ✓`).
8. **Stufe C — *Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik***: Themen-Lyrik-Karussell (alle 134 Verse übersetzt & trainierbar), Live-Editor für Übersetzungen & Ibn-ʿAqīl-Interpretationen, 68 Kapitel-Mindmaps + Gesamt-Mindmap, Majlis- & *Iʿrāb*-Animationen.
- **🎙 Rezitations- & Computer-Auto-Tipp-Studio (`Ctrl+R`)**: Eigenes Menüfenster für Texte & Lyrik aus allen Stufen mit langsamem Computer-Auto-Tippen (`▌`), leuchtender arabischer PC-Tastatur & Selbst-Mittippen.

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 10.0.0
python3 update_from_zip.py dist/bayan-arabic-v10.0.0.zip
```
