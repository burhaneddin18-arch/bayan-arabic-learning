# Bayan (بَيَان) v11.0.0 · Koran-Geschichten (Comics + Gelehrten-Hover), Großes Buchstaben-Tablo & Figma-UI

Ein modernes, im **Figma-UI-Design** gestaltetes **Python-Qt6-Desktop-Programm (PySide6)** zum **Arabischlernen (Stufe 1 · Stufe 2 · Stufe B · Stufe C · Koran-Geschichten)** mit **3.289 vorinstallierten menschlich klingenden neuronalen arabischen MP3-Aussprachen (`ar-SA-HamedNeural`)** und **91 echten passenden Internet-Fotos**!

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
9. **Koran-Geschichten (`9 Koran` — Neu in v11.0.0)**:
   - **Alle 25 großen koranischen Geschichten** (Ādam, Hābīl & Qābīl, Idrīs, Nūḥ, Hūd, Ṣāliḥ, Ibrāhīm, Ismāʿīl, Lūṭ, Isḥāq & Yaʿqūb, Yūsuf, Ayyūb, Schuʿaib, Mūsā & Hārūn, Mūsā & al-Chaḍir, Dāwūd, Sulaimān, Yūnus, Ilyās & Al-Yasaʿ, Zakariyyā & Yaḥyā, Maryam & ʿĪsā, Gefährten der Höhle, Dhū l-Qarnain, Luqmān, Leute des Elefanten) in **einfacher, klarer Erzählung** (100 Szenen, 919 analysierte arabische Wörter).
   - **4-Panel-Comic-Bühne** (respektvolle islamische Bildsprache ohne Prophetengesichter, synchronisiert & klickbar).
   - **Audio-Erzählung mit Live-Highlighter**: Vorlesen mit 100 % lokaler Neural-Stimme (`ar-SA-HamedNeural`), während der goldene Highlighter Wort für Wort mitläuft.
   - **Wort-Hover-Analyse aus klassischen Gelehrtenwerken**: Beim Darüberfahren mit der Maus über **jedes arabische Wort** erscheinen sofort Bedeutung, Wurzel (`الجذر`), **syntaktische Analyse (*Naḥw / Iʿrāb*)** (*Ibn ʿAqīl · Sharḥ al-Alfiyya*, *Sībawaih · al-Kitāb*, *Ibn Hischām · Mughnī al-Labīb*) und **semantische Analyse (*Dilāla / Balāgha*)** (*al-Chalīl ibn Aḥmad · Kitāb al-ʿAin*, *as-Suyūṭī · al-Itqān / al-Muzhir*, *ar-Rāghib al-Iṣfahānī · al-Mufradāt*, *al-Dschurdschānī*, *Ibn Manẓūr*).
- **🎙 Rezitations- & Computer-Auto-Tipp-Studio (`Ctrl+R`)**: Langsames Computer-Auto-Tippen (`▌`) mit leuchtender arabischer PC-Tastatur & Selbst-Mittippen.

## ZIP-Update & Release-Paket (CLI)
```bash
python3 scripts/build_release_zip.py --version 11.0.0
python3 update_from_zip.py dist/bayan-arabic-v11.0.0.zip
```
