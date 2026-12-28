# Bayan (بَيَان) v12.0.0 · 30 Vollständige Koran-Geschichten im Visual-Novel-Kino, Großes Buchstaben-Tablo & Figma-UI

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

## Alle 9 Module + Rezitations-Studio
1. **Stufe 1 — Großes Buchstaben-Tablo & Kreis-Vorschau**: 7×4 Buchstaben-Tablo, schwebende Kreis-Vorschau beim Maus-Hover (**Anfang · Mitte · Ende + Beispielwort** im Kreis), Klick öffnet das Großbild-Karussell (**zuerst Kurzvokale, dann Langvokale + Auto-Sound**).
2. **Großbild-Karussell mit 91 echten Internet-Fotos**: Alle 28 Buchstaben mit Kurzvokal- & Langvokal-Bildern, Klick aufs Bild = Sound + Button **`🌐 Bild aus Internet`**.
3. **Wortpaare & Gruppen**: Buchstaben-, Positions-, Vokal- und 12 Minimalpaar-Filter.
4. **Üben & Quiz**: Hör-, Bilder-, Positions- und Minimalpaar-Quiz.
5. **Template & ZIP**: Eigene Bilder/Audios laden, Wörter ergänzen & ZIP-Updates.
6. **Stufe 2 — 100 animierte Comic-Dialoge & 100 berühmte Sprüche**: 6-Satz-Dialoge, Schreiben, Lückentext & 100-%-Check.
7. **Stufe B — Langsame Grammatik mit Mindmap & 30 Mullah-Nasreddin-Anekdoten (`جُحَا`)**: Animierte Bühne, 6 Grammatik-Lektionen mit Mindmap & 30 Anekdoten.
8. **Stufe C — *Sharḥ Ibn ʿAqīl ʿalā Alfiyyat Ibn Mālik***: Themen-Lyrik-Karussell (134 Verse trainierbar), Live-Editor, 68 Kapitel-Mindmaps + Gesamt-Mindmap, Majlis- & *Iʿrāb*-Animationen.
9. **Koran-Geschichten (`9 Koran` — Komplett neu im Visual-Novel-Kino in v12.0.0)**:
   - **Alle 30 vollständigen koranischen Geschichten (Vollversionen · je 8 Szenen = 240 animierte Szenen · 2.497 analysierte arabische Wörter)**: Alle 25 koranischen Propheten (Ādam bis ʿĪsā, inkl. Dhū l-Kifl) sowie 5 große koranische Gleichnisse & Erzählungen (Gefährten der Höhle, Dhū l-Qarnain, Luqmān, Leute des Elefanten, Zwei Gärten, Besitzer des Gartens, ʿUzair, Āsiya & der Gläubige aus Pharaos Haus).
   - **Eigenes Visual-Novel-Kino-Format mit vielen Animationen**: Vollflächige animierte Bühne mit **16 handgezeichneten Welten** (Sonnen-Salon, Kaaba, Arche im Sturm, geteiltes Meer, Tiefsee, kühlendes Feuer, Höhle, Ägypten-Palast, Kristall-Thronsaal u. v. m.), volumetrische Sonnenstrahlen, Partikel-Systeme (Lichtstaub, Regen, Wellen, Glühwürmchen, Sterne, Blasen, Vögel), animierter Erzähler (*Hakawātī* — respektvolle islamische Bildsprache ohne Prophetengesichter), schwebende **Entdeckungs-Notizen** oben rechts, leuchtendes Mond-Medaillon (`1/8`), goldene Filigran-Zierleiste und glasmorphe Slide-Over-Schubladen (`📚 Geschichten (30)` & `📖 Voller Text & Notizen`).
   - **Auto-Film & Live-Audio-Highlighter**: Vorlesen mit 100 % lokaler Neural-Stimme (`ar-SA-HamedNeural`) über alle 240 Szenen + 30 Lehren, während der goldene Highlighter Wort für Wort mitläuft (`▶ Auto-Film` spielt alle 8 Szenen automatisch nacheinander ab; Pfeiltasten `←`/`→` & `Leertaste`).
   - **Wort-Hover-Analyse aus klassischen Gelehrtenwerken**: Beim Darüberfahren mit der Maus über **jedes der 2.497 arabischen Wörter** erscheinen sofort Bedeutung, Wurzel (`الجذر`), **syntaktische Analyse (*Naḥw / Iʿrāb*)** (*Ibn ʿAqīl · Sharḥ al-Alfiyya*, *Sībawaih · al-Kitāb*, *Ibn Hischām · Mughnī al-Labīb*) und **semantische Analyse (*Dilāla / Balāgha*)** (*al-Chalīl ibn Aḥmad · Kitāb al-ʿAin*, *as-Suyūṭī · al-Itqān / al-Muzhir*, *ar-Rāghib al-Iṣfahānī · al-Mufradāt*, *al-Dschurdschānī*, *Ibn Manẓūr*).
- **🎙 Rezitations- & Computer-Auto-Tipp-Studio (`Ctrl+R`)**: Langsames Computer-Auto-Tippen (`▌`) mit leuchtender arabischer PC-Tastatur & Selbst-Mittippen.

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 12.0.0
python3 update_from_zip.py dist/bayan-arabic-v12.0.0.zip
```
