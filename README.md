# Bayan (بَيَان) v13.1.0 · Wörter-Training mit Wiederholung, 30 Vollständige Koran-Geschichten im Visual-Novel-Kino, Großes Buchstaben-Tablo & Figma-UI

Ein modernes, im **Figma-UI-Design** gestaltetes **Python-Qt6-Desktop-Programm (PySide6)** zum **Arabischlernen (Stufe 1 · Stufe 2 · Stufe B · Stufe C · Koran-Geschichten)** mit **3.450 vorinstallierten menschlich klingenden neuronalen arabischen MP3-Aussprachen (`ar-SA-HamedNeural`)** und **91 echten passenden Internet-Fotos**!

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

## Alle 10 Module + Rezitations-Studio
1. **Stufe 1 — Großes Buchstaben-Tablo & Kreis-Vorschau**: 7×4 Buchstaben-Tablo, schwebende Kreis-Vorschau beim Maus-Hover (**Anfang · Mitte · Ende + Beispielwort** im Kreis), Klick öffnet das Großbild-Karussell (**zuerst Kurzvokale, dann Langvokale + Auto-Sound**).
2. **Großbild-Karussell mit 91 echten Internet-Fotos**: Alle 28 Buchstaben mit Kurzvokal- & Langvokal-Bildern, Klick aufs Bild = Sound + Button **`🌐 Bild aus Internet`**.
3. **Wortpaare & Gruppen**: Buchstaben-, Positions-, Vokal- und 12 Minimalpaar-Filter.
4. **Üben & Quiz**: Hör-, Bilder-, Positions- und Minimalpaar-Quiz.
5. **Template & ZIP**: Eigene Bilder/Audios laden, Wörter ergänzen & ZIP-Updates.
6. **Stufe 2 — 100 animierte Comic-Dialoge & 100 berühmte Sprüche**: 6-Satz-Dialoge, Schreiben, Lückentext & 100-%-Check.
7. **Stufe B — Langsame Grammatik mit Mindmap & 30 Mullah-Nasreddin-Anekdoten (`جُحَا`)**: Animierte Bühne, 6 Grammatik-Lektionen mit Mindmap & 30 Anekdoten.
8. **Stufe C — *Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik***: Themen-Lyrik-Karussell (134 Verse trainierbar), Live-Editor, 68 Kapitel-Mindmaps + Gesamt-Mindmap, Majlis- & *Iʿrāb*-Animationen.
9. **Koran-Geschichten (`9 Koran`, neu in v13.1.0)**: 30 nacherzählte Geschichten mit je 8 Szenen, nicht der Wortlaut des Korans.
   - **Karussell**: Geschichte mit Pfeilen, Mausrad oder Klick auswählen, nach Thema filtern oder suchen.
   - **Vorlesen**: links die Animation, rechts der Text. Er erscheint mit der Stimme Buchstabe für Buchstabe, das gesprochene Wort ist markiert, darunter steht die Umschrift. Tempo: Wort für Wort, Langsam oder Normal.
   - **Wortfenster**: Maus auf ein Wort zeigt Silben, Bedeutung, Wurzel, Wortart und die Aufgabe im Satz. Klick spricht es langsam vor.
   - **Üben**: die Wörter der Geschichte mit allen Methoden aus dem Wörter-Training, dazu „Satz ordnen“.
   - Die Wortanalysen stehen in `scripts/data/quran_words.txt`. `python3 scripts/build_quran_analysis.py` prüft sie gegen die Fallendungen und schreibt sie in die App-Daten.
10. **Wörter-Training (`10 Training` — neu in v13.0.0)**: Wörter aus Stufe 1, Stufe 2 und den Koran-Geschichten sowie eigene Wörter, mit neun Übungsarten (bei den Koran-Geschichten zehn):
   - **Karten, Liste** (zum Abfragen verdeckbar), **Umdrehen, Paare**, **Buchstabieren** und **Diktat** mit langsam mitgeschriebenem Wort, **Schreiben** mit Prüfung (auch vergessene Punkte fallen auf), **Sprechen** mit Aufnahme und Tonkurven im Vergleich, gemischte **Übung**.
   - **Heute wiederholen**: Jede Antwort plant die nächste Wiederholung nach 1, 3, 7, 16, 35 und 90 Tagen. Falsche Wörter kommen am nächsten Tag wieder, unsichere öfter.
   - **Eigene Wörter**: TXT als UTF-8, ein Wort je Zeile: `قَلَم | qalam | Stift | stift.jpg | stift.mp3`. Bild und Ton sind freiwillig und liegen neben der Datei.
- **🎙 Rezitations- & Computer-Auto-Tipp-Studio (`Ctrl+R`)**: Langsames Computer-Auto-Tippen (`▌`) mit leuchtender arabischer PC-Tastatur & Selbst-Mittippen.

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 13.1.0
python3 update_from_zip.py dist/bayan-arabic-v13.1.0.zip
```

## Vorlesen im Takt der Stimme
`app/data/audio_timings.json` enthält für jede Satzaufnahme, wann welches Wort gesprochen wird. Danach laufen Markierung und Auto-Film, und einzelne Koran-Wörter werden aus der Aufnahme ihres Satzes gespielt.
Nach neuen Aufnahmen: `python3 scripts/build_audio_timings.py --all` (braucht ffmpeg, `torch` und `transformers`).

`python3 scripts/build_local_audio_pack.py --rebuild-neural` erzeugt alle Aufnahmen neu, jetzt mit 64 statt 24 kbit/s (braucht Internet, ffmpeg und `edge-tts`).

## Tests
```bash
pip install pytest
python3 -m pytest
```

## Lizenzen
Schrift: Amiri, SIL Open Font License (`static/fonts/Amiri-OFL.txt`).
