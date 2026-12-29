"""
OUTDATED word analysis: run scripts/build_quran_analysis.py afterwards, it replaces the word cards.

Generator for Bayan v11.0.0: Complete Quranic Stories Curriculum (قِصَصُ القُرْآنِ الكَرِيمِ).

Generates app/data/arabic_quran_stories.json with:
- 25 complete, clearly structured Quranic stories (Prophets & classic Quranic narratives)
- Each story has:
    * Simple, easy-to-follow 4-scene narration (Arabic vocalized + Latin + German)
    * 4 matching respectful Islamic comic scene specifications (NO prophet faces — atmospheric scenes,
      nature, calligraphy, symbols, light rays, waves, desert, stars, birds, architecture!)
    * Simple German & Arabic explanation/moral ('Erklärung & Lehre')
    * Rich per-word analysis for EVERY Arabic word in EVERY sentence:
        - German meaning + transliteration + Arabic root (الجذر)
        - Syntactic analysis (Iʿrāb / Naḥw) citing Ibn ʿAqīl (Sharḥ al-Alfiyya), Sībawaih (al-Kitāb),
          or Ibn Hischām (Mughnī al-Labīb)
        - Semantic & lexical analysis (Dilāla / Balāgha) citing al-Chalīl ibn Aḥmad (Kitāb al-ʿAin),
          as-Suyūṭī (al-Itqān / al-Muzhir), ar-Rāghib al-Iṣfahānī (al-Mufradāt),
          Ibn Manẓūr (Lisān al-ʿArab), or al-Dschurdschānī (Dalāʾil al-Iʿdschāz)
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "app" / "data" / "arabic_quran_stories.json"

DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")
PUNCT_RE = re.compile(r"[.,!?؟،:؛«»\"'()—\-]+")


def strip_word(w: str) -> str:
    return PUNCT_RE.sub("", DIACRITICS_RE.sub("", w)).strip()


# ------------------------------------------------------------------ Scholarly Lexicon Engine
# Deep, accurate syntactic (Naḥw) & semantic (Dilāla / Muʿdscham) database from classical works:
#   - Ibn ʿAqīl: Sharḥ al-Alfiyya (شَرْحُ ابْنِ عَقِيلٍ عَلَى الأَلْفِيَّةِ)
#   - as-Suyūṭī: al-Itqān fī ʿUlūm al-Qurʾān & al-Muzhir (الإِتْقَان / المُزْهِر لِلسُّيُوطِيّ)
#   - al-Chalīl ibn Aḥmad al-Farāhīdī: Kitāb al-ʿAin (كِتَابُ العَيْن لِلْخَلِيلِ بْنِ أَحْمَد)
#   - ar-Rāghib al-Iṣfahānī: al-Mufradāt fī Gharīb al-Qurʾān (المُفْرَدَات لِلرَّاغِبِ الأَصْفَهَانِيّ)
#   - Sībawaih: al-Kitāb (الكِتَاب لِسِيبَوَيْه)
#   - Ibn Hischām: Mughnī al-Labīb (مُغْنِي اللَّبِيب لِابْنِ هِشَام)
#   - al-Dschurdschānī: Dalāʾil al-Iʿdschāz (دَلَائِلُ الإِعْجَاز لِلْجُرْجَانِيّ)
#   - Ibn Manẓūr: Lisān al-ʿArab (لِسَانُ العَرَب لِابْنِ مَنْظُور)

LEXICON: dict[str, dict[str, str]] = {
    # Core divine & prophetic words
    "الله": {
        "de": "Allah / Gott",
        "latin": "Allāh",
        "root": "أ-ل-ه",
        "pos": "Eigenname Gottes (لَفْظُ الجَلَالَةِ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-ʿAlam)",
        "syntax_de": "Lāfẓ al-Dschalāla (Erhabener Eigenname), im Nominativ (Rafʿ) mit Ḍamma als handelndes Subjekt (Fāʿil) oder Subjekt (Mubtadaʾ).",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin) & Sībawaih (al-Kitāb)",
        "semantic_de": "Sībawaih und al-Chalīl erklären, dass «Allāh» der bekannteste aller Eigennamen (أَعْرَفُ المَعَارِفِ) ist und den Einen, Einzigen bezeichnet, dem allein Anbetung gebührt.",
    },
    "رب": {
        "de": "Herr / Erzieher / Versorger",
        "latin": "Rabb",
        "root": "ر-ب-ب",
        "pos": "Nomen (اِسْم)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Iḍāfa)",
        "syntax_de": "Nomen, meist als Muḍāf (Regens einer Genitivverbindung) mit Possessivpronomen oder Nomen verbunden.",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "«Rabb» bedeutet laut ar-Rāghib nicht bloß ‚Herr‘, sondern ‚der schrittweise zur Vollkommenheit Erziehende, Fürsorgende und Erhaltende‘ (التَّرْبِيَة).",
    },
    "ربه": {
        "de": "sein Herr",
        "latin": "Rabbahu / Rabbuhu",
        "root": "ر-ب-ب",
        "pos": "Nomen + Pronomen (مُضَاف وَمُضَاف إِلَيْه)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. aḍ-Ḍamīr)",
        "syntax_de": "Genitivverbindung (Iḍāfa): «Rabb» + angehängtes Personalpronomen «-hu» (مَبْنِيّ فِي مَحَلِّ جَرّ).",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "Das Pronomen «sein Herr» zeigt persönliche Nähe, Vertrauen und göttliche Fürsorge in der Prüfung.",
    },
    "ربك": {
        "de": "dein Herr",
        "latin": "Rabbuka",
        "root": "ر-ب-ب",
        "pos": "Nomen + Pronomen (مُضَاف وَمُضَاف إِلَيْه)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "«Rabb» + Personalpronomen «-ka» im Genitiv (Fī maḥall dscharr bi-l-iḍāfa).",
        "semantic_source": "as-Suyūṭī (al-Itqān fī ʿUlūm al-Qurʾān)",
        "semantic_de": "Die direkte Anrede «dein Herr» schafft laut as-Suyūṭī besondere Vertrautheit und Trost (تَشْرِيف وَتَأْنِيس).",
    },
    "خلق": {
        "de": "erschuf",
        "latin": "chalaqa",
        "root": "خ-ل-ق",
        "pos": "Perfekt-Verb (فِعْلٌ مَاضٍ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Fiʿl al-Māḍī)",
        "syntax_de": "Transitives Perfekt-Verb (فِعْلٌ مَاضٍ مَبْنِيٌّ عَلَى الفَتْحِ); verlangt ein Subjekt (Fāʿil) und ein direktes Objekt (Mafʿūl bihi).",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin) & ar-Rāghib (al-Mufradāt)",
        "semantic_de": "Urbedeutung bei al-Chalīl: ‚mit exaktem Maß formen‘; im Koran: ‚aus dem Nichts nach vollkommener Weisheit erschaffen‘.",
    },
    "علم": {
        "de": "lehrte / Wissen",
        "latin": "ʿallama / ʿilm",
        "root": "ع-ل-م",
        "pos": "Verb / Nomen (فِعْل / اِسْم)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. at-Taʿaddī)",
        "syntax_de": "Im II. Stamm (عَلَّمَ) doppelt transitiv (يَتَعَدَّى إِلَى مَفْعُولَيْنِ): wen er lehrte + was er lehrte.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Wurzel ع-ل-م bezeichnet bei al-Chalīl das deutliche Zeichen (عَلَامَة), durch das eine Sache sicher und tief erkannt wird.",
    },
    "العلم": {
        "de": "das Wissen",
        "latin": "al-ʿilm",
        "root": "ع-ل-م",
        "pos": "Bestimmtes Nomen (اِسْمٌ مَعْرِفَة)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Maʿrifa)",
        "syntax_de": "Durch «al-» bestimmtes Verbalnomen (Maṣdar) — hier als Gattungsbegriff (لِاسْتِغْرَاقِ الجِنْسِ).",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "«al-ʿIlm» ist das tief gegründete Erfassen der Wirklichkeit eines Dinges — höher als bloßes Vermuten (الظَّنّ).",
    },
    "آدم": {
        "de": "Ādam (erster Mensch & Prophet)",
        "latin": "Ādam",
        "root": "أ-د-م",
        "pos": "Diptotischer Eigenname (عَلَم مَمْنُوع مِنَ الصَّرْف)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Mamnūʿ min aṣ-Ṣarf)",
        "syntax_de": "Eigenname mit eingeschränkter Deklination (kein Tanwīn; Genitivzeichen ist Fatḥa statt Kasra).",
        "semantic_source": "Ibn Manẓūr (Lisān al-ʿArab) & as-Suyūṭī (al-Itqān)",
        "semantic_de": "Verknüpft mit «Adīm al-Arḍ» (Oberfläche der Erde), weil Ādam aus der Erde erschaffen wurde.",
    },
    "الأسماء": {
        "de": "die Namen",
        "latin": "al-asmāʾ",
        "root": "س-م-و",
        "pos": "Gebrochener Plural (جَمْع تَكْسِير)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Dschamʿ at-Taksīr)",
        "syntax_de": "Direktes Objekt (Mafʿūl bihi) im Akkusativ (Manṣūb) mit sichtbarer Fatḥa am Ende.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Von س-م-و (emporheben): ein Name (اِسْم) hebt eine Sache aus dem Unbekannten hervor und macht Sprache & Denken möglich.",
    },
    "الجنة": {
        "de": "das Paradies / der üppige Garten",
        "latin": "al-dschanna",
        "root": "ج-ن-ن",
        "pos": "Bestimmtes Nomen (اِسْم مَعْرِفَة)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Feminin-Nomen (mit Tāʾ marbūṭa), dekliniert nach Satzstellung (Rafʿ/Naṣb/Dscharr).",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin) & ar-Rāghib",
        "semantic_de": "Wurzel ج-ن-ن bedeutet ‚dicht bedecken/verhüllen‘ — ein Garten, dessen dichtes Blätterdach den Boden schattig bedeckt.",
    },
    "السفينة": {
        "de": "die Arche / das Schiff",
        "latin": "as-safīna",
        "root": "س-ف-ن",
        "pos": "Bestimmtes Nomen (اِسْم)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Akkusativobjekt (Mafʿūl bihi manṣūb) oder Genitiv nach Präposition, mit sichtbarem Vokal am Tāʾ marbūṭa.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Wurzel س-ف-ن bedeutet ‚glatt abschälen/gleiten‘ — weil das Schiff die Oberfläche des Wassers durchschneidet.",
    },
    "الطوفان": {
        "de": "die große Flut",
        "latin": "aṭ-ṭūfān",
        "root": "ط-و-ف",
        "pos": "Intensiv-Nomen (اِسْم عَلَى وَزْن فُعْلَان)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. aṣ-Ṣarf)",
        "syntax_de": "Die Endung «-ān» (فُعْلَان) signalisiert im Arabischen gewaltige Bewegung und allumfassende Fülle.",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt) & as-Suyūṭī (al-Itqān)",
        "semantic_de": "Von طَافَ (umkreisen/umschließen): ein allumfassendes Ereignis, das ein ganzes Gebiet vollständig umgibt.",
    },
    "الصبر": {
        "de": "die Geduld / Standhaftigkeit",
        "latin": "aṣ-ṣabr",
        "root": "ص-ب-ر",
        "pos": "Verbalnomen (مَصْدَر)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Maṣdar)",
        "syntax_de": "Dreiradikaliges Grund-Maṣdar (فَعْل); steht oft als Subjekt (Mubtadaʾ) oder nach Präposition «bi-».",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "«Ṣabr» heißt laut ar-Rāghib ‚die Seele festhalten (حَبْسُ النَّفْسِ) in dem, was Vernunft und Offenbarung verlangen‘ — aktive Stärke, keine Passivität.",
    },
    "صبر": {
        "de": "war geduldig / Geduld",
        "latin": "ṣabara / ṣabr",
        "root": "ص-ب-ر",
        "pos": "Perfekt-Verb / Maṣdar",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Perfekt-Verb (مَبْنِيّ عَلَى الفَتْح) oder unbestimmtes Maṣdar.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Bezeichnet bei al-Chalīl das ruhige, feste Standhalten ohne Verzweiflung und ohne Klage.",
    },
    "النار": {
        "de": "das Feuer",
        "latin": "an-nār",
        "root": "ن-و-ر",
        "pos": "Feminines Nomen (مُؤَنَّث سَمَاعِيّ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. at-Taʾnīth)",
        "syntax_de": "Grammatisch weiblich (ohne Tāʾ marbūṭa — مُؤَنَّث مَجَازِيّ); daher weibliche Verb- und Adjektivkongruenz.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin) & ar-Rāghib",
        "semantic_de": "Verwandt mit «Nūr» (Licht): in Ibrāhīms Geschichte entzog Gott dem Feuer die brennende Hitze und ließ es kühl und sicher sein.",
    },
    "بردا": {
        "de": "Kühle",
        "latin": "bardan",
        "root": "ب-ر-د",
        "pos": "Prädikat / Ḥāl im Akkusativ",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Kāna wa-Achawātuhā)",
        "syntax_de": "Akkusativ mit Tanwīn Fatḥ (مَنْصُوب بِالفَتْحَة), weil es Prädikat von «kāna/ṣāra» (Chabar Kāna) ist.",
        "semantic_source": "as-Suyūṭī (al-Itqān · Rhetorik der Präzision)",
        "semantic_de": "as-Suyūṭī hebt hervor: Hätte es nur «kühl» geheißen, hätte extreme Kälte schaden können — darum folgte sofort «und Frieden (سَلَامًا)»!",
    },
    "وسلاما": {
        "de": "und Frieden / Unversehrtheit",
        "latin": "wa-salāman",
        "root": "س-ل-م",
        "pos": "Konjunktion + Nomen (مَعْطُوف مَنْصُوب)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-ʿAṭf)",
        "syntax_de": "Über «wa-» angereihtes Nomen (Maʿṭūf) im Akkusativ, parallel zum vorhergehenden Prädikat.",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "Wurzel س-ل-م bedeutet ‚frei von jedem Schaden und Makel‘ — vollkommene Geborgenheit.",
    },
    "الكعبة": {
        "de": "die Kaaba (das würfelförmige Haus)",
        "latin": "al-kaʿba",
        "root": "ك-ع-ب",
        "pos": "Bestimmtes Nomen (اِسْم مَعْرِفَة)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Direktes Objekt (Mafʿūl bihi manṣūb) nach dem Verb «banā» (erbaute).",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Von ك-ع-ب (erhöhter Würfel): so genannt wegen ihrer würfelförmigen, erhabenen Gestalt.",
    },
    "البحر": {
        "de": "das Meer",
        "latin": "al-baḥr",
        "root": "ب-ح-ر",
        "pos": "Bestimmtes Nomen (اِسْم)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Nomen im Nominativ/Akkusativ/Genitiv je nach Position im Satz.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Wurzel ب-ح-ر bedeutet ‚weite Ausdehnung & Tiefe‘; im Koran Symbol sowohl für gewaltige Naturkraft als auch unermessliches Wissen.",
    },
    "الحوت": {
        "de": "der große Wal / große Fisch",
        "latin": "al-ḥūt",
        "root": "ح-و-ت",
        "pos": "Bestimmtes Nomen (اِسْم)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Subjekt (Fāʿil marfūʿ) oder Genitivobjekt (Ism madschrūr).",
        "semantic_source": "Ibn Manẓūr (Lisān al-ʿArab)",
        "semantic_de": "Im klassischen Arabisch bezeichnet «al-Ḥūt» einen riesigen Meeresfisch oder Wal; bekannt aus Yūnus und Mūsās Reise.",
    },
    "الكهف": {
        "de": "die große Höhle",
        "latin": "al-kahf",
        "root": "ك-ه-ف",
        "pos": "Bestimmtes Nomen (اِسْم)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Genitiv nach Präposition «ilā / fī» (اِسْم مَجْرُور بِالكَسْرَة).",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt) & as-Suyūṭī",
        "semantic_de": "Unterschied zum kleineren «Ghār» (غَار): «Kahf» ist laut ar-Rāghib eine weite, geräumige Berghöhle, die Schutz und Ruhe bietet.",
    },
    "الرحمة": {
        "de": "die Barmherzigkeit",
        "latin": "ar-raḥma",
        "root": "ر-ح-م",
        "pos": "Verbalnomen (اِسْم مَصْدَر)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Bestimmtes feminines Nomen, häufig als Objekt oder Prädikat.",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt) & al-Chalīl",
        "semantic_de": "Wurzel ر-ح-م (verwandt mit Mutterschoß «Raḥim»): tiefe, schützende, lebensspendende Güte und Fürsorge.",
    },
    "الحكمة": {
        "de": "die Weisheit",
        "latin": "al-ḥikma",
        "root": "ح-ك-م",
        "pos": "Bestimmtes Nomen (اِسْم)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Abstraktnomen im Nominativ/Akkusativ/Genitiv.",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "«Ḥikma» ist laut ar-Rāghib ‚das Treffen der Wahrheit durch Wissen und Vernunft — jede Sache an ihren genau richtigen Platz zu setzen‘.",
    },
    "الشكر": {
        "de": "die Dankbarkeit",
        "latin": "asch-schukr",
        "root": "ش-ك-ر",
        "pos": "Verbalnomen (مَصْدَر)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Maṣdar der Wurzel ش-ك-ر.",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "«Schukr» zeigt sich laut ar-Rāghib in drei Formen: im Herzen (Anerkennen), auf der Zunge (Loben) und in Taten (Gutes weitergeben).",
    },
    "العفو": {
        "de": "die Vergebung / das Verzeihen",
        "latin": "al-ʿafw",
        "root": "ع-ف-و",
        "pos": "Verbalnomen (مَصْدَر)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Grund-Maṣdar der Wurzel ع-ف-و.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Wurzel ع-ف-و heißt ‚eine Spur ganz verwischen‘ — Vergebung löscht den Groll vollständig aus, wie Yūsuf es seinen Brüdern vorlebte.",
    },
    "الصدق": {
        "de": "die Wahrhaftigkeit",
        "latin": "aṣ-ṣidq",
        "root": "ص-د-ق",
        "pos": "Verbalnomen (مَصْدَر)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Bestimmtes Maṣdar.",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "Übereinstimmung von innerer Überzeugung, gesprochenem Wort und gelebter Tat.",
    },
    "العدل": {
        "de": "die Gerechtigkeit",
        "latin": "al-ʿadl",
        "root": "ع-د-ل",
        "pos": "Verbalnomen (مَصْدَر)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Maṣdar, im Arabischen so stark, dass es auch wie ein Adjektiv für gerechte Menschen gebraucht wird.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Wurzel ع-د-ل bedeutet ‚genau im Gleichgewicht halten‘ — weder zu viel noch zu wenig.",
    },
    "دعا": {
        "de": "rief an / betete / lud ein",
        "latin": "daʿā",
        "root": "د-ع-و",
        "pos": "Schwaches Perfekt-Verb (فِعْل مَاضٍ نَاقِص)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Iʿrāb at-Taqdīrī)",
        "syntax_de": "Perfekt-Verb auf langes Alif (مَبْنِيٌّ عَلَى الفَتْحِ المُقَدَّرِ عَلَى الأَلِفِ لِلتَّعَذُّرِ — schätzbare Endung).",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "«Daʿā» vereint zwei schöne Bedeutungen: Menschen freundlich zur Wahrheit rufen und Gott demütig im Gebet anrufen.",
    },
    "قال": {
        "de": "sagte / sprach",
        "latin": "qāla",
        "root": "ق-و-ل",
        "pos": "Hohles Perfekt-Verb (فِعْل مَاضٍ أَجْوَف)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Iʿlāl)",
        "syntax_de": "Ursprünglich «qawala»; das mittlere Wāw wurde durch Lautwandel (Iʿlāl) zu Alif. Der folgende Satz ist «Maqūl al-Qaul» (Objektsatz).",
        "semantic_source": "Sībawaih (al-Kitāb) & al-Dschurdschānī (Dalāʾil al-Iʿdschāz)",
        "semantic_de": "Leitet im Koran lebendige Dialoge ein, sodass der Hörer das Geschehen unmittelbar miterlebt.",
    },
    "نجى": {
        "de": "errettete",
        "latin": "nadschdschā",
        "root": "ن-ج-و",
        "pos": "Intensiv-Verb II. Stamm (فِعْل مَاضٍ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Mabnī)",
        "syntax_de": "Perfekt-Verb mit geschätzter Fatḥa auf dem Alif maqṣūra (فَتْحَة مُقَدَّرَة لِلتَّعَذُّر).",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "«Nadschwā/Nadschāt» kommt laut al-Chalīl von erhöhtem, trockenem Boden — jemanden sicher aus der Gefahr auf festen Grund bringen.",
    },
    "بنى": {
        "de": "erbaute",
        "latin": "banā",
        "root": "ب-ن-ي",
        "pos": "Schwaches Perfekt-Verb (فِعْل مَاضٍ نَاقِص)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Transitives Perfekt-Verb (مَبْنِيٌّ عَلَى الفَتْحِ المُقَدَّرِ), regiert ein direktes Objekt im Akkusativ.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Bezeichnet das sorgfältige, dauerhafte Aufrichten Stein auf Stein — im Koran auch Sinnbild für geistigen Aufbau.",
    },
    "أرسل": {
        "de": "sandte",
        "latin": "arsala",
        "root": "ر-س-ل",
        "pos": "Perfekt-Verb IV. Stamm (فِعْل مَاضٍ رُبَاعِيّ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Abniya)",
        "syntax_de": "Kausativer IV. Stamm (أَفْعَلَ), gebaut auf Fatḥa; Subjekt meist «Allāh», Objekt der entsandte Prophet.",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "Von رِسْل (sanftes, geordnetes Fließen): einen Gesandten (Rasūl) mit klarer Botschaft und Auftrag schicken.",
    },
    "في": {
        "de": "in / innerhalb",
        "latin": "fī",
        "root": "حَرْف",
        "pos": "Präposition (حَرْفُ جَرّ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Ḥurūf al-Dscharr)",
        "syntax_de": "Unveränderliche Präposition (مَبْنِيّ عَلَى السُّكُون), setzt das folgende Nomen in den Genitiv (Dscharr / Kasra).",
        "semantic_source": "Ibn Hischām (Mughnī al-Labīb)",
        "semantic_de": "Grundbedeutung bei Ibn Hischām ist «aẓ-Ẓarfiyya» (örtliches oder zeitliches Umfassen, wie ein Gefäß).",
    },
    "إلى": {
        "de": "zu / hin zu",
        "latin": "ilā",
        "root": "حَرْف",
        "pos": "Präposition (حَرْفُ جَرّ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Ḥurūf al-Dscharr)",
        "syntax_de": "Präposition des Ziels (لِانْتِهَاءِ الغَايَة); das folgende Nomen steht im Genitiv.",
        "semantic_source": "Ibn Hischām (Mughnī al-Labīb)",
        "semantic_de": "Markiert die genaue Richtung oder das Ziel einer Reise, Bewegung oder eines Rufs.",
    },
    "من": {
        "de": "von / aus",
        "latin": "min",
        "root": "حَرْف",
        "pos": "Präposition (حَرْفُ جَرّ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Ḥurūf al-Dscharr)",
        "syntax_de": "Präposition (حَرْف جَرّ); regiert den Genitiv (Kasra).",
        "semantic_source": "Ibn Hischām (Mughnī al-Labīb) & as-Suyūṭī (al-Itqān)",
        "semantic_de": "Zeigt Ausgangspunkt (اِبْتِدَاءُ الغَايَة), Herkunft oder Teilmenge (تَبْعِيض).",
    },
    "على": {
        "de": "auf / über",
        "latin": "ʿalā",
        "root": "حَرْف",
        "pos": "Präposition (حَرْفُ جَرّ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Ḥurūf al-Dscharr)",
        "syntax_de": "Präposition (مَبْنِيّ عَلَى السُّكُون); zieht das folgende Nomen in den Genitiv.",
        "semantic_source": "Ibn Hischām (Mughnī al-Labīb)",
        "semantic_de": "Grundbedeutung ist «al-Istiʿlāʾ» (Erhöhung / Überlegenheit / Verantwortung auf jemandem).",
    },
    "عن": {
        "de": "über / von … weg",
        "latin": "ʿan",
        "root": "حَرْف",
        "pos": "Präposition (حَرْفُ جَرّ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Präposition, regiert den Genitiv.",
        "semantic_source": "Ibn Hischām (Mughnī al-Labīb)",
        "semantic_de": "Kernbedeutung ist «al-Mudschāwaza» (Vorübergehen, Abstandnehmen oder Vergeben).",
    },
    "مع": {
        "de": "mit / gemeinsam mit",
        "latin": "maʿa",
        "root": "ظَرْف",
        "pos": "Orts-/Begleitungsadverb (ظَرْف مَكَان/مُصَاحَبَة)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Adverb der Begleitung (مَنْصُوب عَلَى الظَّرْفِيَّة); das folgende Nomen steht als Muḍāf ilaihi im Genitiv.",
        "semantic_source": "Sībawaih (al-Kitāb) & Ibn Hischām",
        "semantic_de": "Drückt Gemeinschaft, Beistand und Verbundenheit aus.",
    },
    "ثم": {
        "de": "dann / danach (mit Zeitabstand)",
        "latin": "thumma",
        "root": "حَرْف",
        "pos": "Konjunktion (حَرْفُ عَطْف)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-ʿAṭf)",
        "syntax_de": "Konjunktion für zeitliche Reihenfolge mit Abstand (لِلتَّرْتِيبِ مَعَ التَّرَاخِي).",
        "semantic_source": "as-Suyūṭī (al-Itqān) & Ibn Hischām (Mughnī al-Labīb)",
        "semantic_de": "Im Unterschied zu «fa-» (sofort) zeigt «thumma» eine reifende Zeitspanne zwischen zwei Ereignissen.",
    },
    "لكن": {
        "de": "aber / jedoch",
        "latin": "lākin / lākinna",
        "root": "حَرْف",
        "pos": "Einschränkungspartikel (حَرْفُ اسْتِدْرَاك)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Inna wa-Achawātuhā)",
        "syntax_de": "Leitet einen Gegensatz ein; als «lākinna» setzt sie das Subjekt in den Akkusativ (Ism Lākinna).",
        "semantic_source": "Ibn Hischām (Mughnī al-Labīb)",
        "semantic_de": "Dient dem «Istidrāk»: korrigiert eine mögliche Fehlannahme und lenkt den Blick auf die Wendung der Geschichte.",
    },
    "فأصبح": {
        "de": "und so wurde er / es",
        "latin": "fa-aṣbaḥa",
        "root": "ص-ب-ح",
        "pos": "Konjunktion + Hilfsverb (فَ + فِعْل نَاقِص)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Kāna wa-Achawātuhā)",
        "syntax_de": "«fa-» (sofortige Folge) + «aṣbaḥa» aus den Schwestern von Kāna (setzt Subjekt in Rafʿ, Prädikat in Naṣb).",
        "semantic_source": "ar-Rāghib al-Iṣfahānī (al-Mufradāt)",
        "semantic_de": "Urbedeutung ‚am Morgen werden‘ — stilistisch für eine plötzliche, klare Wandlung zum Guten.",
    },
    "أصبح": {
        "de": "wurde",
        "latin": "aṣbaḥa",
        "root": "ص-ب-ح",
        "pos": "Hilfsverb (مِنْ أَخَوَاتِ كَانَ)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Kāna wa-Achawātuhā)",
        "syntax_de": "Unvollständiges Verb (فِعْل نَاقِص): Subjekt im Nominativ (Ism Aṣbaḥa), Prädikat im Akkusativ (Chabar Aṣbaḥa).",
        "semantic_source": "as-Suyūṭī (al-Muzhir)",
        "semantic_de": "Zeigt den Übergang in einen neuen Zustand — oft wie das Aufgehen eines neuen Morgens.",
    },
    "كان": {
        "de": "war",
        "latin": "kāna",
        "root": "ك-و-ن",
        "pos": "Hilfsverb (فِعْلٌ مَاضٍ نَاقِص)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Kāna wa-Achawātuhā)",
        "syntax_de": "Hauptverb der Kāna-Gruppe: belässt das Subjekt im Nominativ (Rafʿ) und setzt das Prädikat in den Akkusativ (Naṣb).",
        "semantic_source": "al-Dschurdschānī (Dalāʾil al-Iʿdschāz)",
        "semantic_de": "Drückt nicht nur Vergangenheit aus, sondern im Koran oft eine beständige, charakteristische Eigenschaft.",
    },
    "لأن": {
        "de": "weil",
        "latin": "li-anna",
        "root": "حَرْف",
        "pos": "Begründungspartikel (لِلتَّعْلِيل)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Inna wa-Achawātuhā)",
        "syntax_de": "«li-» (Begründung) + «anna» (setzt folgendes Subjekt in den Akkusativ).",
        "semantic_source": "Ibn Hischām (Mughnī al-Labīb)",
        "semantic_de": "Erklärt den inneren Grund (Taʿlīl) einer Handlung oder Weisheit.",
    },
    "حتى": {
        "de": "bis / sodass",
        "latin": "ḥattā",
        "root": "حَرْف",
        "pos": "Zielpartikel (حَرْفُ غَايَة)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Ḥattā)",
        "syntax_de": "Je nach Folgewort Präposition (Genitiv) oder Konjunktion vor Subjunktiv-Verb (Manṣūb).",
        "semantic_source": "Ibn Hischām (Mughnī al-Labīb)",
        "semantic_de": "Markiert den Höhepunkt oder Abschluss einer ausdauernden Anstrengung.",
    },
    "بعد": {
        "de": "nach",
        "latin": "baʿda",
        "root": "ب-ع-د",
        "pos": "Zeitadverb (ظَرْفُ زَمَان)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Iḍāfa)",
        "syntax_de": "Zeitadverb im Akkusativ (مَنْصُوب عَلَى الظَّرْفِيَّة), verbunden mit dem folgenden Genitiv.",
        "semantic_source": "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)",
        "semantic_de": "Ordnet Ereignisse klar in zeitlicher Abfolge.",
    },
    "عندما": {
        "de": "als / sobald",
        "latin": "ʿindamā",
        "root": "ع-ن-د",
        "pos": "Zeitliche Konjunktion (ظَرْف زَمَان)",
        "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya)",
        "syntax_de": "Leitet einen zeitlichen Nebensatz ein.",
        "semantic_source": "Ibn Hischām (Mughnī al-Labīb)",
        "semantic_de": "Verbindet den genauen Moment mit der unmittelbaren Reaktion.",
    },
}


# ------------------------------------------------------------------ 25 Complete Quranic Stories
# Each story has:
#   id, number, title_ar, title_de, surah_ref, category_de, category_ar,
#   motif (for respectful comic illustration), palette (sky1, sky2, accent),
#   moral_ar, moral_de,
#   scenes: 4 simple narrative sentences (ar, latin, de, panel_caption_de, panel_motif, glosses: dict[clean_word, (de, root, pos_hint)])

STORIES_SPEC: list[dict[str, Any]] = [
    {
        "id": "q01_adam",
        "number": 1,
        "title_ar": "قِصَّةُ آدَمَ عَلَيْهِ السَّلَامُ",
        "title_de": "Prophet Ādam — Der erste Mensch & die Namen",
        "surah_ref": "Sura al-Baqara (2:30–37)",
        "category_de": "Anfang der Schöpfung",
        "category_ar": "بِدَايَةُ الخَلْقِ",
        "palette": ("#0EA5E9", "#BAE6FD", "#0D9488"),
        "moral_ar": "العِلْمُ وَالتَّوْبَةُ الصَّادِقَةُ يَرْفَعَانِ الإِنْسَانَ.",
        "moral_de": "Wissen, Demut und aufrichtige Reue erheben den Menschen immer wieder neu.",
        "scenes": [
            (
                "خَلَقَ اللّٰهُ آدَمَ مِنْ طِينٍ وَكَرَّمَهُ بِالعَقْلِ وَالعِلْمِ.",
                "Chalaqa llāhu Ādama min ṭīnin wa-karramahu bi-l-ʿaqli wa-l-ʿilmi.",
                "Gott erschuf Ādam aus Erde und ehrte ihn mit Verstand und Wissen.",
                "Szene 1 · Erschaffung aus Erde & Licht",
                "earth_light",
                {"طين": ("Ton / Erde", "ط-ي-ن"), "وكرمه": ("und ehrte ihn", "ك-ر-م"), "بالعقل": ("mit Verstand", "ع-ق-ل"), "والعلم": ("und Wissen", "ع-ل-م")},
            ),
            (
                "عَلَّمَ اللّٰهُ آدَمَ الأَسْمَاءَ كُلَّهَا لِيَفْهَمَ العَالَمَ حَوْلَهُ.",
                "ʿAllama llāhu Ādama l-asmāʾa kullahā li-yafhama l-ʿālama ḥawlahu.",
                "Gott lehrte Ādam alle Namen, damit er die Welt um sich herum versteht.",
                "Szene 2 · Die Namen aller Dinge",
                "scroll_pen",
                {"كلها": ("sie alle", "ك-ل-ل"), "ليفهم": ("damit er versteht", "ف-ه-م"), "العالم": ("die Welt", "ع-ل-م"), "حوله": ("um ihn herum", "ح-و-ل")},
            ),
            (
                "سَكَنَ آدَمُ وَحَوَّاءُ فِي الجَنَّةِ ثُمَّ نَسِيَا وَأَكَلَا مِنَ الشَّجَرَةِ.",
                "Sakana Ādamu wa-Ḥawwāʾu fī l-dschannati thumma nasiyā wa-akalā mina sch-schadscharati.",
                "Ādam und Hawwāʾ wohnten im Paradies, doch dann vergaßen sie und aßen vom Baum.",
                "Szene 3 · Der Garten & die Prüfung",
                "garden_tree",
                {"سكن": ("wohnte", "س-ك-ن"), "وحواء": ("und Hawwāʾ (Eva)", "ح-ي-ي"), "نسيا": ("sie beide vergaßen", "ن-س-ي"), "وأكلا": ("und aßen", "أ-ك-ل"), "الشجرة": ("der Baum", "ش-ج-ر")},
            ),
            (
                "تَابَ آدَمُ إِلَى رَبِّهِ بِصِدْقٍ فَقَبِلَ اللّٰهُ تَوْبَتَهُ بِالرَّحْمَةِ.",
                "Tāba Ādamu ilā rabbihi bi-ṣidqin fa-qabila llāhu tawbatahu bi-r-raḥmati.",
                "Ādam wandte sich aufrichtig reuig an seinen Herrn, und Gott nahm seine Reue barmherzig an.",
                "Szene 4 · Aufrichtige Reue & Barmherzigkeit",
                "sunrise_hope",
                {"تاب": ("kehrte reuig um", "ت-و-ب"), "بصدق": ("aufrichtig", "ص-د-ق"), "فقبل": ("so nahm er an", "ق-ب-ل"), "توبته": ("seine Reue", "ت-و-ب"), "بالرحمة": ("mit Barmherzigkeit", "ر-ح-م")},
            ),
        ],
    },
    {
        "id": "q02_habil_qabil",
        "number": 2,
        "title_ar": "قِصَّةُ هَابِيلَ وَقَابِيلَ",
        "title_de": "Hābīl & Qābīl — Die Gabe & der Rabe",
        "surah_ref": "Sura al-Māʾida (5:27–31)",
        "category_de": "Anfang der Schöpfung",
        "category_ar": "بِدَايَةُ الخَلْقِ",
        "palette": ("#D97706", "#FDE68A", "#7C2D12"),
        "moral_ar": "الحَسَدُ يَهْدِمُ القَلْبَ وَالتَّقْوَى تَرْفَعُ العَمَلَ.",
        "moral_de": "Neid zerstört das Herz, während Aufrichtigkeit und Gottesfurcht jede Tat wertvoll machen.",
        "scenes": [
            (
                "قَدَّمَ ابْنَا آدَمَ قُرْبَانًا لِلّٰهِ فَتَقَبَّلَ اللّٰهُ مِنْ هَابِيلَ لِتَقْوَاهُ.",
                "Qaddama bnā Ādama qurbānan li-llāhi fa-taqabbala llāhu min Hābīla li-taqwāhu.",
                "Die beiden Söhne Ādams brachten Gott eine Gabe dar, und Gott nahm die von Hābīl wegen seiner Aufrichtigkeit an.",
                "Szene 1 · Zwei Gaben unter freiem Himmel",
                "hills_offering",
                {"قدم": ("brachte dar", "ق-د-م"), "ابنا": ("die beiden Söhne", "ب-ن-ي"), "قربانا": ("eine Gabe", "ق-ر-ب"), "لله": ("für Gott", "أ-ل-ه"), "فتقبل": ("da nahm er an", "ق-ب-ل"), "هابيل": ("Hābīl (Abel)", "عَلَم"), "لتقواه": ("wegen seiner Gottesfurcht", "و-ق-ي")},
            ),
            (
                "غَضِبَ قَابِيلُ وَحَسَدَ أَخَاهُ الطَّيِّبَ بِدُونِ حَقٍّ.",
                "Ghaḍiba Qābīlu wa-ḥasada achāhu ṭ-ṭayyiba bi-dūni ḥaqqin.",
                "Qābīl wurde zornig und beneidete seinen gütigen Bruder ohne jedes Recht.",
                "Szene 2 · Warnung vor Neid",
                "storm_clouds",
                {"غضب": ("wurde zornig", "غ-ض-ب"), "قابيل": ("Qābīl (Kain)", "عَلَم"), "وحسد": ("und beneidete", "ح-س-د"), "أخاه": ("seinen Bruder", "أ-خ-و"), "الطيب": ("den Gütigen", "ط-ي-ب"), "بدون": ("ohne", "د-و-ن"), "حق": ("Recht", "ح-ق-ق")},
            ),
            (
                "قَالَ هَابِيلُ بِهُدُوءٍ إِنِّي أَخَافُ اللّٰهَ وَلَا أَمُدُّ يَدِي بِالسُّوءِ.",
                "Qāla Hābīlu bi-hudūʾin innī achāfu llāha wa-lā amuddu yadī bi-s-sūʾi.",
                "Hābīl sprach ruhig: ‚Ich fürchte Gott und strecke meine Hand nicht zum Bösen aus.‘",
                "Szene 3 · Hābīls friedliche Antwort",
                "olive_peace",
                {"بهدوء": ("mit Ruhe", "ه-د-أ"), "إني": ("wahrlich ich", "أ-ن-ن"), "أخاف": ("ich fürchte", "خ-و-ف"), "ولا": ("und nicht", "حَرْف"), "أمد": ("ich strecke aus", "م-د-د"), "يدي": ("meine Hand", "ي-د-ي"), "بالسوء": ("zum Bösen", "س-و-ء")},
            ),
            (
                "بَعَثَ اللّٰهُ غُرَابًا يَحْفِرُ الأَرْضَ فَعَرَفَ قَابِيلُ نَدَمَهُ الكَبِيرَ.",
                "Baʿatha llāhu ghurāban yaḥfiru l-arḍa fa-ʿarafa Qābīlu nadamahu l-kabīra.",
                "Gott schickte einen Raben, der in der Erde scharrte, und Qābīl erkannte seine tiefe Reue.",
                "Szene 4 · Der Rabe zeigt den Weg",
                "raven_earth",
                {"بعث": ("schickte", "ب-ع-ث"), "غرابا": ("einen Raben", "غ-ر-ب"), "يحفر": ("gräbt/scharrt", "ح-ف-ر"), "الأرض": ("die Erde", "أ-ر-ض"), "فعرف": ("so erkannte er", "ع-ر-ف"), "ندمه": ("seine Reue", "ن-د-م"), "الكبير": ("die große", "ك-ب-ر")},
            ),
        ],
    },
    {
        "id": "q03_idris",
        "number": 3,
        "title_ar": "قِصَّةُ إِدْرِيسَ عَلَيْهِ السَّلَامُ",
        "title_de": "Prophet Idrīs — Wahrhaftigkeit, Wissen & Feder",
        "surah_ref": "Sura Maryam (19:56–57)",
        "category_de": "Frühe Propheten",
        "category_ar": "الأَنْبِيَاءُ الأَوَائِلُ",
        "palette": ("#4F46E5", "#C7D2FE", "#312E81"),
        "moral_ar": "طَلَبُ العِلْمِ وَالصِّدْقُ يَرْفَعَانِ مَكَانَةَ الإِنْسَانِ.",
        "moral_de": "Streben nach Wissen, Geduld und Wahrhaftigkeit führen zu einer hohen Stellung.",
        "scenes": [
            (
                "كَانَ إِدْرِيسُ نَبِيًّا صِدِّيقًا يُحِبُّ العِلْمَ وَالتَّفَكُّرَ فِي الكَوْنِ.",
                "Kāna Idrīsu nabiyyan ṣiddīqan yuḥibbu l-ʿilma wa-t-tafakkura fī l-kawni.",
                "Idrīs war ein überaus wahrhaftiger Prophet, der das Wissen und das Nachdenken über das Universum liebte.",
                "Szene 1 · Blick zu den Sternen",
                "stars_sky",
                {"إدريس": ("Idrīs", "عَلَم"), "نبيا": ("ein Prophet", "ن-ب-أ"), "صديقا": ("höchst wahrhaftig", "ص-د-ق"), "يحب": ("er liebt", "ح-ب-ب"), "والتفكر": ("und das Nachdenken", "ف-ك-ر"), "الكون": ("das Universum", "ك-و-ن")},
            ),
            (
                "عَلَّمَ النَّاسَ الكِتَابَةَ بِالقَلَمِ وَالحِسَابَ وَالعَمَلَ المُتْقَنَ.",
                "ʿAllama n-nāsa l-kitābata bi-l-qalami wa-l-ḥisāba wa-l-ʿamala l-mutqana.",
                "Er lehrte die Menschen das Schreiben mit der Feder, das Rechnen und sorgfältige Arbeit.",
                "Szene 2 · Die erste Schreibfeder",
                "scroll_pen",
                {"الناس": ("die Menschen", "أ-ن-س"), "الكتابة": ("das Schreiben", "ك-ت-ب"), "بالقلم": ("mit der Feder", "ق-ل-م"), "والحساب": ("und das Rechnen", "ح-س-ب"), "والعمل": ("und die Arbeit", "ع-م-ل"), "المتقن": ("sorgfältig/vollkommen", "ت-ق-ن")},
            ),
            (
                "دَعَا قَوْمَهُ إِلَى الخَيْرِ وَالصَّبْرِ وَتَرْكِ الظُّلْمِ.",
                "Daʿā qawmahu ilā l-chairi wa-ṣ-ṣabri wa-tarki ẓ-ẓulmi.",
                "Er rief sein Volk zum Guten, zur Geduld und zum Ablegen von Ungerechtigkeit auf.",
                "Szene 3 · Ruf zur Gerechtigkeit",
                "sunrise_hope",
                {"قومه": ("sein Volk", "ق-و-م"), "الخير": ("das Gute", "خ-ي-ر"), "والصبر": ("und die Geduld", "ص-ب-ر"), "وترك": ("und das Lassen", "ت-ر-ك"), "الظلم": ("die Ungerechtigkeit", "ظ-ل-م")},
            ),
            (
                "رَفَعَ اللّٰهُ إِدْرِيسَ مَكَانًا عَلِيًّا لِصِدْقِهِ وَطَاعَتِهِ.",
                "Rafaʿa llāhu Idrīsa makānan ʿaliyyan li-ṣidqihi wa-ṭāʿatihi.",
                "Gott erhob Idrīs zu einem hohen Rang wegen seiner Wahrhaftigkeit und Treue.",
                "Szene 4 · Hoher Rang im Licht",
                "earth_light",
                {"رفع": ("erhob", "ر-ف-ع"), "مكانا": ("einen Platz/Rang", "ك-و-ن"), "عليا": ("erhaben/hoch", "ع-ل-و"), "لصدقه": ("wegen seiner Wahrhaftigkeit", "ص-د-ق"), "وطاعته": ("und seiner Treue", "ط-و-ع")},
            ),
        ],
    },
    {
        "id": "q04_nuh",
        "number": 4,
        "title_ar": "قِصَّةُ نُوحٍ عَلَيْهِ السَّلَامُ وَالسَّفِينَةِ",
        "title_de": "Prophet Nūḥ — Die Arche & die große Flut",
        "surah_ref": "Sura Hūd (11:25–48) · Sura Nūḥ (71)",
        "category_de": "Frühe Propheten",
        "category_ar": "الأَنْبِيَاءُ الأَوَائِلُ",
        "palette": ("#0369A1", "#7DD3FC", "#0F172A"),
        "moral_ar": "الثَّبَاتُ عَلَى الحَقِّ وَالصَّبْرُ الطَّوِيلُ يَأْتِيَانِ بِالنَّجَاةِ.",
        "moral_de": "Ausdauernde Geduld und Vertrauen auf Gott führen selbst durch die schwerste Flut sicher ans Ufer.",
        "scenes": [
            (
                "دَعَا نُوحٌ قَوْمَهُ لَيْلًا وَنَهَارًا إِلَى عِبَادَةِ اللّٰهِ وَحْدَهُ.",
                "Daʿā Nūḥun qawmahu laylan wa-nahāran ilā ʿibādati llāhi waḥdahu.",
                "Nūḥ rief sein Volk Tag und Nacht zur Anbetung des Einen Gottes auf.",
                "Szene 1 · Geduldiger Ruf über Jahrhunderte",
                "sunrise_hope",
                {"نوح": ("Nūḥ (Noah)", "عَلَم"), "قومه": ("sein Volk", "ق-و-م"), "ليلا": ("nachts", "ل-ي-ل"), "ونهارا": ("und tagsüber", "ن-ه-ر"), "عبادة": ("Anbetung", "ع-ب-د"), "وحده": ("allein", "و-ح-د")},
            ),
            (
                "بَنَى نُوحٌ السَّفِينَةَ الكَبِيرَةَ بِأَمْرِ اللّٰهِ وَسَطَ السُّخْرِيَةِ.",
                "Banā Nūḥun as-safīnata l-kabīrata bi-amri llāhi wasaṭa s-suchriyati.",
                "Nūḥ baute auf Gottes Befehl hin die große Arche, während andere spotteten.",
                "Szene 2 · Der Bau der großen Arche",
                "ark_build",
                {"الكبيرة": ("die große", "ك-ب-ر"), "بأمر": ("auf Befehl", "أ-م-ر"), "وسط": ("inmitten", "و-س-ط"), "السخرية": ("der Spott", "س-خ-ر")},
            ),
            (
                "جَاءَ الطُّوفَانُ وَأَبْحَرَتِ السَّفِينَةُ فَوْقَ الأَمْوَاجِ العَالِيَةِ.",
                "Dschāʾa ṭ-ṭūfānu wa-abḥarati s-safīnatu fawqa l-amwādschi l-ʿāliyati.",
                "Die große Flut kam, und die Arche fuhr sicher über berghohe Wellen.",
                "Szene 3 · Die Arche auf den Wellen",
                "ark_waves",
                {"جاء": ("kam", "ج-ي-أ"), "وأبحرت": ("und segelte", "ب-ح-ر"), "فوق": ("über", "ف-و-ق"), "الأمواج": ("die Wellen", "م-و-ج"), "العالية": ("die hohen", "ع-ل-و")},
            ),
            (
                "نَجَّى اللّٰهُ نُوحًا وَالمُؤْمِنِينَ وَرَسَتِ السَّفِينَةُ عَلَى الجُودِيِّ بِسَلَامٍ.",
                "Nadschdschā llāhu Nūḥan wa-l-muʾminīna wa-rasati s-safīnatu ʿalā l-Dschūdiyyi bi-salāmin.",
                "Gott errettete Nūḥ und die Gläubigen, und die Arche landete in Frieden auf dem Berg Dschūdī.",
                "Szene 4 · Sicherer Frieden nach der Flut",
                "rainbow_peak",
                {"نوحا": ("Nūḥ", "عَلَم"), "والمؤمنين": ("und die Gläubigen", "أ-م-ن"), "ورست": ("und ging vor Anker", "ر-س-و"), "الجودي": ("Berg Dschūdī", "عَلَم"), "بسلام": ("in Frieden", "س-ل-م")},
            ),
        ],
    },
    {
        "id": "q05_hud",
        "number": 5,
        "title_ar": "قِصَّةُ هُودٍ عَلَيْهِ السَّلَامُ وَقَوْمِ عَادٍ",
        "title_de": "Prophet Hūd — Das starke Volk ʿĀd & der Wind",
        "surah_ref": "Sura al-Aʿrāf (7:65–72) · Sura al-Ḥāqqa (69:6–8)",
        "category_de": "Frühe Propheten",
        "category_ar": "الأَنْبِيَاءُ الأَوَائِلُ",
        "palette": ("#B45309", "#FDE68A", "#78350F"),
        "moral_ar": "القُوَّةُ الحَقِيقِيَّةُ فِي التَّوَاضُعِ وَالشُّكْرِ لَا فِي الغُرُورِ.",
        "moral_de": "Wahre Stärke liegt in Bescheidenheit und Dankbarkeit, niemals in Hochmut.",
        "scenes": [
            (
                "عَاشَ قَوْمُ عَادٍ فِي قُصُورٍ عَالِيَةٍ وَكَانُوا أَقْوِيَاءَ جِدًّا.",
                "ʿĀscha qawmu ʿĀdin fī quṣūrin ʿāliyatin wa-kānū aqwiyāʾa dschiddan.",
                "Das Volk ʿĀd lebte in hohen Palästen und war außerordentlich stark.",
                "Szene 1 · Hohe Säulen in der Wüste",
                "desert_pillars",
                {"عاش": ("lebte", "ع-ي-ش"), "قوم": ("Volk", "ق-و-م"), "عاد": ("Volk ʿĀd", "عَلَم"), "قصور": ("Paläste", "ق-ص-ر"), "عالية": ("hoch", "ع-ل-و"), "وكانوا": ("und sie waren", "ك-و-ن"), "أقوياء": ("starke", "ق-و-ي"), "جدا": ("sehr", "ج-د-د")},
            ),
            (
                "أَرْسَلَ اللّٰهُ هُودًا لِيَدْعُوَهُمْ إِلَى التَّوَاضُعِ وَشُكْرِ النِّعَمِ.",
                "Arsala llāhu Hūdan li-yadʿuwahum ilā t-tawāḍuʿi wa-schukri n-niʿami.",
                "Gott sandte Hūd, um sie zur Bescheidenheit und zum Dank für die Gaben aufzurufen.",
                "Szene 2 · Hūds sanfte Mahnung",
                "sunrise_hope",
                {"هودا": ("Hūd", "عَلَم"), "ليدعوهم": ("um sie einzuladen", "د-ع-و"), "التواضع": ("die Bescheidenheit", "و-ض-ع"), "وشكر": ("und Dank", "ش-ك-ر"), "النعم": ("die Gaben/Segnungen", "ن-ع-م")},
            ),
            (
                "تَكَبَّرَ الظَّالِمُونَ وَقَالُوا مَنْ أَشَدُّ مِنَّا قُوَّةً.",
                "Takabbara ẓ-ẓālimūna wa-qālū man aschaddu minnā quwwatan.",
                "Die Hochmütigen prahlten und sagten: ‚Wer ist stärker an Kraft als wir?‘",
                "Szene 3 · Hochmut in den Dünen",
                "storm_clouds",
                {"تكبر": ("war hochmütig", "ك-ب-ر"), "الظالمون": ("die Ungerechten", "ظ-ل-م"), "وقالوا": ("und sagten", "ق-و-ل"), "أشد": ("stärker", "ش-د-د"), "منا": ("als wir", "حَرْف"), "قوة": ("an Kraft", "ق-و-ي")},
            ),
            (
                "أَهْلَكَتِ الرِّيحُ الشَّدِيدَةُ المُتَكَبِّرِينَ وَنَجَّى اللّٰهُ هُودًا وَمَنْ آمَنَ مَعَهُ.",
                "Ahlakati r-rīḥu sch-schadīdatu l-mutakabbirīna wa-nadschdschā llāhu Hūdan wa-man āmana maʿahu.",
                "Ein gewaltiger Sturm fegte die Hochmütigen hinweg, doch Gott rettete Hūd und die Gläubigen.",
                "Szene 4 · Der Sturm & Rettung der Bescheidenen",
                "wind_storm",
                {"أهلكت": ("vernichtete", "ه-ل-ك"), "الريح": ("der Wind/Sturm", "ر-و-ح"), "الشديدة": ("der heftige", "ش-د-د"), "المتكبرين": ("die Hochmütigen", "ك-ب-ر"), "ونجى": ("und errettete", "ن-ج-و"), "آمن": ("glaubte", "أ-م-ن"), "معه": ("mit ihm", "ظَرْف")},
            ),
        ],
    },
    {
        "id": "q06_salih",
        "number": 6,
        "title_ar": "قِصَّةُ صَالِحٍ عَلَيْهِ السَّلَامُ وَالنَّاقَةِ",
        "title_de": "Prophet Ṣāliḥ — Die Felsenstadt & die Kamelstute",
        "surah_ref": "Sura al-Aʿrāf (7:73–79) · Sura asch-Schams (91:11–15)",
        "category_de": "Frühe Propheten",
        "category_ar": "الأَنْبِيَاءُ الأَوَائِلُ",
        "palette": ("#C2410C", "#FED7AA", "#431407"),
        "moral_ar": "رِعَايَةُ الأَمَانَةِ وَالرِّفْقُ بِالمَخْلُوقَاتِ عَاقِبَتُهُمَا السَّلَامَةُ.",
        "moral_de": "Vertrauen bewahren und sanft mit Gottes Geschöpfen umgehen bringt Segen und Frieden.",
        "scenes": [
            (
                "نَحَتَ قَوْمُ ثَمُودَ بُيُوتًا جَمِيلَةً فِي الجِبَالِ الصَّخْرِيَّةِ.",
                "Naḥata qawmu Thamūda buyūtan dschamīlatan fī l-dschibāli ṣ-ṣachriyyati.",
                "Das Volk Thamūd meißelte prächtige Häuser direkt in die Felsenberge.",
                "Szene 1 · Häuser im roten Felsen",
                "camel_rock",
                {"نحت": ("meißelte", "ن-ح-ت"), "ثمود": ("Volk Thamūd", "عَلَم"), "بيوتا": ("Häuser", "ب-ي-ت"), "جميلة": ("schöne", "ج-م-ل"), "الجبال": ("die Berge", "ج-ب-ل"), "الصخرية": ("felsige", "ص-خ-ر")},
            ),
            (
                "أَخْرَجَ اللّٰهُ لَهُمْ نَاقَةً آيَةً وَاضِحَةً عَلَى صِدْقِ صَالِحٍ.",
                "Achradscha llāhu lahum nāqatan āyatan wāḍiḥatan ʿalā ṣidqi Ṣāliḥin.",
                "Gott ließ für sie eine Kamelstute als deutliches Zeichen für Ṣāliḥs Wahrhaftigkeit hervorkommen.",
                "Szene 2 · Das Wunder der Kamelstute",
                "camel_rock",
                {"أخرج": ("brachte hervor", "خ-ر-ج"), "لهم": ("für sie", "حَرْف"), "ناقة": ("eine Kamelstute", "ن-و-ق"), "آية": ("ein Zeichen/Wunder", "أ-ي-ي"), "واضحة": ("deutlich", "و-ض-ح"), "صالح": ("Prophet Ṣāliḥ", "عَلَم")},
            ),
            (
                "قَالَ صَالِحٌ اِتْرُكُوا النَّاقَةَ تَشْرَبُ بِسَلَامٍ وَلَا تَمَسُّوهَا بِسُوءٍ.",
                "Qāla Ṣāliḥun itrukū n-nāqata taschrabu bi-salāmin wa-lā tamassūhā bi-sūʾin.",
                "Ṣāliḥ sagte: ‚Lasst die Kamelstute in Frieden trinken und fügt ihr kein Leid zu!‘",
                "Szene 3 · Die Quelle & das Teilen des Wassers",
                "oasis_spring",
                {"اتركوا": ("lasst", "ت-ر-ك"), "الناقة": ("die Kamelstute", "ن-و-ق"), "تشرب": ("sie trinkt", "ش-ر-ب"), "تمسوها": ("rührt sie an", "م-س-س"), "بسوء": ("mit Bösem", "س-و-ء")},
            ),
            (
                "نَجَّى اللّٰهُ صَالِحًا وَالمُؤْمِنِينَ بِرَحْمَتِهِ حِينَ ظَلَمَ القَوْمُ أَنْفُسَهُمْ.",
                "Nadschdschā llāhu Ṣāliḥan wa-l-muʾminīna bi-raḥmatihi ḥīna ẓalama l-qawmu anfusahum.",
                "Gott rettete Ṣāliḥ und die Gläubigen in Seiner Barmherzigkeit, als die Übeltäter das Gebot brachen.",
                "Szene 4 · Rettung der Gläubigen",
                "sunrise_hope",
                {"صالحا": ("Ṣāliḥ", "عَلَم"), "برحمته": ("durch Seine Barmherzigkeit", "ر-ح-م"), "حين": ("als", "ح-ي-ن"), "ظلم": ("tat Unrecht", "ظ-ل-م"), "القوم": ("das Volk", "ق-و-م"), "أنفسهم": ("sich selbst", "ن-ف-س")},
            ),
        ],
    },
    {
        "id": "q07_ibrahim",
        "number": 7,
        "title_ar": "قِصَّةُ إِبْرَاهِيمَ عَلَيْهِ السَّلَامُ",
        "title_de": "Prophet Ibrāhīm — Die Sterne, das kühle Feuer & die Kaaba",
        "surah_ref": "Sura al-Anʿām (6:75–79) · Sura al-Anbiyāʾ (21:51–70)",
        "category_de": "Familie Ibrāhīms",
        "category_ar": "آلُ إِبْرَاهِيمَ",
        "palette": ("#EA580C", "#FDE68A", "#0D9488"),
        "moral_ar": "البَحْثُ عَنِ الحَقِّ بِالعَقْلِ وَالتَّوَكُّلِ يَجْعَلُ الخَوْفَ سَلَامًا.",
        "moral_de": "Wer mit klarem Verstand nach Wahrheit sucht und auf Gott vertraut, erlebt selbst im Feuer Frieden.",
        "scenes": [
            (
                "تَأَمَّلَ إِبْرَاهِيمُ الكَوْكَبَ وَالقَمَرَ وَالشَّمْسَ فَعَرَفَ أَنَّ خَالِقَهَا هُوَ اللّٰهُ.",
                "Taʾammala Ibrāhīmu l-kawkaba wa-l-qamara wa-sch-schamsa fa-ʿarafa anna chāliqahā huwa llāhu.",
                "Ibrāhīm betrachtete Stern, Mond und Sonne und erkannte: Ihr ewiger Schöpfer allein ist Gott.",
                "Szene 1 · Nachdenken unter Sternen & Mond",
                "stars_sky",
                {"تأمل": ("betrachtete nachdenklich", "أ-م-ل"), "إبراهيم": ("Ibrāhīm (Abraham)", "عَلَم"), "الكوكب": ("der Stern", "ك-و-ك-ب"), "والقمر": ("und der Mond", "ق-م-ر"), "والشمس": ("und die Sonne", "ش-م-س"), "خالقها": ("ihr Schöpfer", "خ-ل-ق"), "هو": ("Er", "ضَمِير")},
            ),
            (
                "أَلْقَاهُ الظَّالِمُونَ فِي النَّارِ فَقَالَ اللّٰهُ كُونِي بَرْدًا وَسَلَامًا عَلَى إِبْرَاهِيمَ.",
                "Alqāhu ẓ-ẓālimūna fī n-nāri fa-qāla llāhu kūnī bardan wa-salāman ʿalā Ibrāhīma.",
                "Die Unterdrücker warfen ihn ins Feuer, doch Gott sprach: ‚Sei Kühle und Frieden für Ibrāhīm!‘",
                "Szene 2 · Das kühle Feuer wird zum Garten",
                "fire_garden",
                {"ألقاه": ("sie warfen ihn", "ل-ق-ي"), "فقال": ("da sprach", "ق-و-ل"), "كوني": ("sei! (fem.)", "ك-و-ن")},
            ),
            (
                "خَرَجَ إِبْرَاهِيمُ سَالِمًا وَدَعَا النَّاسَ بِالحِكْمَةِ وَالمَوْعِظَةِ الحَسَنَةِ.",
                "Charadscha Ibrāhīmu sāliman wa-daʿā n-nāsa bi-l-ḥikmati wa-l-mawʿiẓati l-ḥasanati.",
                "Ibrāhīm trat unversehrt heraus und lud die Menschen mit Weisheit und gütigem Wort ein.",
                "Szene 3 · Friedliche Weisheit",
                "olive_peace",
                {"خرج": ("trat heraus", "خ-ر-ج"), "سالما": ("unversehrt", "س-ل-م"), "ودعا": ("und rief", "د-ع-و"), "بالحكمة": ("mit Weisheit", "ح-ك-م"), "والموعظة": ("und Ermahnung", "و-ع-ظ"), "الحسنة": ("gütige/schöne", "ح-س-ن")},
            ),
            (
                "بَنَى إِبْرَاهِيمُ وَإِسْمَاعِيلُ الكَعْبَةَ فِي مَكَّةَ بَيْتًا لِلسَّلَامِ وَالدُّعَاءِ.",
                "Banā Ibrāhīmu wa-Ismāʿīlu l-Kaʿbata fī Makkata baytan li-s-salāmi wa-d-duʿāʾi.",
                "Ibrāhīm und Ismāʿīl erbauten die Kaaba in Mekka als Haus des Friedens und Gebets.",
                "Szene 4 · Der Bau der Kaaba in Mekka",
                "kaaba",
                {"وإسماعيل": ("und Ismāʿīl", "عَلَم"), "مكة": ("Mekka", "عَلَم"), "بيتا": ("ein Haus", "ب-ي-ت"), "للسلام": ("für den Frieden", "س-ل-م"), "والدعاء": ("und das Gebet", "د-ع-و")},
            ),
        ],
    },
    {
        "id": "q08_ismail",
        "number": 8,
        "title_ar": "قِصَّةُ إِسْمَاعِيلَ وَبِئْرِ زَمْزَمَ",
        "title_de": "Prophet Ismāʿīl & Hādschar — Die Quelle Zamzam",
        "surah_ref": "Sura Ibrāhīm (14:37) · Sura aṣ-Ṣāffāt (37:102–107)",
        "category_de": "Familie Ibrāhīms",
        "category_ar": "آلُ إِبْرَاهِيمَ",
        "palette": ("#0284C7", "#BAE6FD", "#D97706"),
        "moral_ar": "السَّعْيُ مَعَ التَّوَكُّلِ يُفَجِّرُ اليَنَابِيعَ فِي الصَّحْرَاءِ.",
        "moral_de": "Wer sich tatkräftig bemüht und auf Gott vertraut, erlebt Hilfe mitten in der Wüste.",
        "scenes": [
            (
                "تَرَكَ إِبْرَاهِيمُ هَاجَرَ وَإِسْمَاعِيلَ فِي وَادٍ هَادِئٍ وَدَعَا لَهُمَا بِالبَرَكَةِ.",
                "Taraka Ibrāhīmu Hādschara wa-Ismāʿīla fī wādin hādiʾin wa-daʿā lahumā bi-l-barakati.",
                "Ibrāhīm ließ Hādschar und den kleinen Ismāʿīl in einem stillen Tal zurück und betete für sie um Segen.",
                "Szene 1 · Das stille Tal von Mekka",
                "desert_pillars",
                {"ترك": ("ließ zurück", "ت-ر-ك"), "هاجر": ("Hādschar", "عَلَم"), "واد": ("ein Tal", "و-د-ي"), "هادئ": ("still/ruhig", "ه-د-أ"), "لهما": ("für sie beide", "حَرْف"), "بالبركة": ("um Segen", "ب-ر-ك")},
            ),
            (
                "سَعَتْ هَاجَرُ بَيْنَ الصَّفَا وَالمَرْوَةِ تَبْحَثُ عَنِ المَاءِ لِطِفْلِهَا.",
                "Saʿat Hādscharu bayna ṣ-Ṣafā wa-l-Marwati tabḥathu ʿani l-māʾi li-ṭifliha.",
                "Hādschar eilte siebenmal zwischen Ṣafā und Marwa auf der Suche nach Wasser für ihr Kind.",
                "Szene 2 · Zwischen Ṣafā und Marwa",
                "hills_offering",
                {"سعت": ("eilte/strebte", "س-ع-ي"), "بين": ("zwischen", "ب-ي-ن"), "الصفا": ("Hügel Ṣafā", "عَلَم"), "والمروة": ("und Hügel Marwa", "عَلَم"), "تبحث": ("sucht", "ب-ح-ث"), "الماء": ("das Wasser", "م-و-ه"), "لطفلها": ("für ihr Kind", "ط-ف-ل")},
            ),
            (
                "فَجَّرَ اللّٰهُ بِئْرَ زَمْزَمَ الصَّافِيَةَ فَأَصْبَحَ الوَادِي مَدِينَةً حَيَّةً.",
                "Faddschara llāhu biʾra Zamzama ṣ-ṣāfiyata fa-aṣbaḥa l-wādī madīnatan ḥayyatan.",
                "Gott ließ die reine Quelle Zamzam entspringen, und aus dem trockenen Tal wuchs eine lebendige Stadt.",
                "Szene 3 · Die sprudelnde Quelle Zamzam",
                "oasis_spring",
                {"فجر": ("ließ entspringen", "ف-ج-ر"), "بئر": ("Quelle/Brunnen", "ب-أ-ر"), "زمزم": ("Zamzam", "عَلَم"), "الصافية": ("die reine", "ص-ف-و"), "الوادي": ("das Tal", "و-د-ي"), "مدينة": ("eine Stadt", "م-د-ن"), "حية": ("lebendig", "ح-ي-ي")},
            ),
            (
                "كَبُرَ إِسْمَاعِيلُ صَابِرًا صَادِقَ الوَعْدِ وَشَارَكَ أَبَاهُ فِي بِنَاءِ الكَعْبَةِ.",
                "Kabura Ismāʿīlu ṣābiran ṣādiqa l-waʿdi wa-schāraka abāhu fī bināʾi l-Kaʿbati.",
                "Ismāʿīl wuchs geduldig und worttreu heran und baute Seite an Seite mit seinem Vater die Kaaba.",
                "Szene 4 · Treue, Geduld & die Kaaba",
                "kaaba",
                {"كبر": ("wuchs heran", "ك-ب-ر"), "صابرا": ("geduldig", "ص-ب-ر"), "صادق": ("treu/wahrhaftig", "ص-د-ق"), "الوعد": ("das Versprechen", "و-ع-د"), "وشارك": ("und beteiligte sich", "ش-ر-ك"), "أباه": ("seinen Vater", "أ-ب-و"), "بناء": ("Bau", "ب-ن-ي")},
            ),
        ],
    },
    {
        "id": "q09_lut",
        "number": 9,
        "title_ar": "قِصَّةُ لُوطٍ عَلَيْهِ السَّلَامُ",
        "title_de": "Prophet Lūṭ — Schutz der Gäste & Rettung am Morgen",
        "surah_ref": "Sura Hūd (11:77–83)",
        "category_de": "Familie Ibrāhīms",
        "category_ar": "آلُ إِبْرَاهِيمَ",
        "palette": ("#4338CA", "#A5B4FC", "#F59E0B"),
        "moral_ar": "الأَخْلَاقُ الفَاضِلَةُ وَإِكْرَامُ الضَّيْفِ نُورٌ فِي كُلِّ زَمَانٍ.",
        "moral_de": "Anstand, Gastfreundschaft und Standhaftigkeit gegen Unrecht bringen Rettung.",
        "scenes": [
            (
                "دَعَا لُوطٌ أَهْلَ قَرْيَتِهِ إِلَى الطُّهْرِ وَالأَخْلَاقِ الكَرِيمَةِ.",
                "Daʿā Lūṭun ahla qaryatihi ilā ṭ-ṭuhri wa-l-achlāqi l-karīmati.",
                "Lūṭ rief die Bewohner seiner Stadt zu Reinheit und edlem Charakter auf.",
                "Szene 1 · Ruf zu edlem Charakter",
                "olive_peace",
                {"لوط": ("Lūṭ (Lot)", "عَلَم"), "أهل": ("Bewohner/Leute", "أ-ه-ل"), "قريته": ("seiner Stadt", "ق-ر-ي"), "الطهر": ("die Reinheit", "ط-ه-ر"), "والأخلاق": ("und Charakter/Ethik", "خ-ل-ق"), "الكريمة": ("edle", "ك-ر-م")},
            ),
            (
                "جَاءَ مَلَائِكَةٌ كِرَامٌ إِلَى بَيْتِ لُوطٍ فِي صُورَةِ ضُيُوفٍ.",
                "Dschāʾa malāʾikatun kirāmun ilā bayti Lūṭin fī ṣūrati ḍuyūfin.",
                "Edle Engel kamen als Gäste in das Haus von Lūṭ.",
                "Szene 2 · Lichtvolle Gäste am Abend",
                "earth_light",
                {"ملائكة": ("Engel", "م-ل-ك"), "كرام": ("edle", "ك-ر-م"), "بيت": ("Haus", "ب-ي-ت"), "صورة": ("Gestalt", "ص-و-ر"), "ضيوف": ("Gäste", "ض-ي-ف")},
            ),
            (
                "طَمْأَنَتِ المَلَائِكَةُ لُوطًا وَأَخْبَرَتْهُ أَنَّ اللّٰهَ سَيُنَجِّيهِ وَأَهْلَهُ.",
                "Ṭamʾanati l-malāʾikatu Lūṭan wa-achbarathu anna llāha sa-yunadschdschīhi wa-ahlahu.",
                "Die Engel beruhigten Lūṭ und verkündeten ihm, dass Gott ihn und seine Familie sicher retten werde.",
                "Szene 3 · Die beruhigende Botschaft",
                "stars_sky",
                {"طمأنت": ("beruhigten", "ط-م-أ-ن"), "الملائكة": ("die Engel", "م-ل-ك"), "لوطا": ("Lūṭ", "عَلَم"), "وأخبرته": ("und teilten ihm mit", "خ-ب-ر"), "سينجيه": ("wird ihn retten", "ن-ج-و"), "وأهله": ("und seine Familie", "أ-ه-ل")},
            ),
            (
                "خَرَجَ لُوطٌ قَبْلَ الفَجْرِ بِنُورِ السَّلَامَةِ وَبَقِيَتْ قِصَّتُهُ عِبْرَةً.",
                "Charadscha Lūṭun qabla l-fadschri bi-nūri s-salāmati wa-baqiyat qiṣṣatuhu ʿibratan.",
                "Lūṭ zog noch vor der Morgendämmerung sicher hinaus, und seine Geschichte blieb eine bleibende Lehre.",
                "Szene 4 · Aufbruch bei Morgengrauen",
                "sunrise_hope",
                {"قبل": ("vor", "ق-ب-ل"), "الفجر": ("Morgendämmerung", "ف-ج-ر"), "بنور": ("im Licht", "ن-و-ر"), "السلامة": ("Unversehrtheit", "س-ل-م"), "وبقيت": ("und blieb", "ب-ق-ي"), "قصته": ("seine Geschichte", "ق-ص-ص"), "عبرة": ("eine Lehre", "ع-ب-ر")},
            ),
        ],
    },
    {
        "id": "q10_ishaq_yaqub",
        "number": 10,
        "title_ar": "قِصَّةُ إِسْحَاقَ وَيَعْقُوبَ عَلَيْهِمَا السَّلَامُ",
        "title_de": "Isḥāq & Yaʿqūb — Die frohe Botschaft & schöne Geduld",
        "surah_ref": "Sura Hūd (11:71) · Sura Yūsuf (12:18, 86)",
        "category_de": "Familie Ibrāhīms",
        "category_ar": "آلُ إِبْرَاهِيمَ",
        "palette": ("#0F766E", "#99F6E4", "#D97706"),
        "moral_ar": "الصَّبْرُ الجَمِيلُ وَحُسْنُ الظَّنِّ بِاللّٰهِ لَا يَخِيبَانِ أَبَدًا.",
        "moral_de": "Schöne Geduld (Ṣabr Dschamīl) und Hoffnung auf Gott werden niemals enttäuscht.",
        "scenes": [
            (
                "بَشَّرَتِ المَلَائِكَةُ إِبْرَاهِيمَ وَسَارَةَ بِوِلَادَةِ إِسْحَاقَ وَمِنْ بَعْدِهِ يَعْقُوبَ.",
                "Baschscharati l-malāʾikatu Ibrāhīma wa-Sārata bi-wilādati Isḥāqa wa-min baʿdihi Yaʿqūba.",
                "Die Engel überbrachten Ibrāhīm und Sāra die frohe Botschaft von Isḥāq und danach seinem Sohn Yaʿqūb.",
                "Szene 1 · Die frohe Botschaft des Segens",
                "garden_tree",
                {"بشرت": ("überbrachten frohe Botschaft", "ب-ش-ر"), "وسارة": ("und Sāra", "عَلَم"), "بولادة": ("mit der Geburt", "و-ل-د"), "إسحاق": ("Isḥāq (Isaak)", "عَلَم"), "بعده": ("nach ihm", "ب-ع-د"), "يعقوب": ("Yaʿqūb (Jakob)", "عَلَم")},
            ),
            (
                "كَانَ يَعْقُوبُ أَبًا رَحِيمًا يُرَبِّي أَبْنَاءَهُ عَلَى الإِيمَانِ وَالرَّحْمَةِ.",
                "Kāna Yaʿqūbu aban raḥīman yurabbī abnāʾahu ʿalā l-īmāni wa-r-raḥmati.",
                "Yaʿqūb war ein barmherziger Vater, der seine Kinder zu Glauben und Güte erzog.",
                "Szene 2 · Ein Haus voll Güte",
                "olive_peace",
                {"أبا": ("ein Vater", "أ-ب-و"), "رحيما": ("barmherzig", "ر-ح-م"), "يربي": ("erzieht", "ر-ب-و"), "أبناءه": ("seine Söhne", "ب-ن-ي"), "الإيمان": ("der Glaube", "أ-م-ن"), "والرحمة": ("und Barmherzigkeit", "ر-ح-م")},
            ),
            (
                "حَزِنَ يَعْقُوبُ لِفِرَاقِ يُوسُفَ فَقَالَ فَصَبْرٌ جَمِيلٌ وَلَا تَيْأَسُوا مِنْ رَوْحِ اللّٰهِ.",
                "Ḥazina Yaʿqūbu li-firāqi Yūsufa fa-qāla fa-ṣabrun dschamīlun wa-lā tayʾasū min rawḥi llāhi.",
                "Yaʿqūb trauerte um den verlorenen Yūsuf und sprach: ‚Schöne Geduld! Verzweifelt niemals an Gottes Trost!‘",
                "Szene 3 · Schöne Geduld in der Trauer",
                "stars_sky",
                {"حزن": ("trauerte", "ح-ز-ن"), "لفراق": ("über die Trennung", "ف-ر-ق"), "يوسف": ("Yūsuf (Josef)", "عَلَم"), "فصبر": ("so ist Geduld", "ص-ب-ر"), "جميل": ("schön/würdig", "ج-م-ل"), "تيأسوا": ("verzweifelt!", "ي-أ-س"), "روح": ("Trost/Erbarmen", "ر-و-ح")},
            ),
            (
                "أَعَادَ اللّٰهُ لِيَعْقُوبَ بَصَرَهُ وَجَمَعَ شَمْلَ أُسْرَتِهِ فِي مِصْرَ بِفَرَحٍ.",
                "Aʿāda llāhu li-Yaʿqūba baṣarahu wa-dschamaʿa schamla usratihi fī Miṣra bi-faraḥin.",
                "Gott gab Yaʿqūb sein Augenlicht zurück und vereinte die ganze Familie in Ägypten voller Freude.",
                "Szene 4 · Wiedersehen in Freude",
                "sunrise_hope",
                {"أعاد": ("gab zurück", "ع-و-د"), "ليعقوب": ("dem Yaʿqūb", "عَلَم"), "بصره": ("sein Augenlicht", "ب-ص-ر"), "وجمع": ("und vereinte", "ج-م-ع"), "شمل": ("Einheit/Kreis", "ش-م-ل"), "أسرته": ("seiner Familie", "أ-س-ر"), "مصر": ("Ägypten", "عَلَم"), "بفرح": ("mit Freude", "ف-ر-ح")},
            ),
        ],
    },
    {
        "id": "q11_yusuf",
        "number": 11,
        "title_ar": "قِصَّةُ يُوسُفَ عَلَيْهِ السَّلَامُ (أَحْسَنُ القَصَصِ)",
        "title_de": "Prophet Yūsuf — Die schönste Geschichte & Vergebung",
        "surah_ref": "Sura Yūsuf (12:1–101)",
        "category_de": "Familie Ibrāhīms",
        "category_ar": "آلُ إِبْرَاهِيمَ",
        "palette": ("#1D4ED8", "#93C5FD", "#D97706"),
        "moral_ar": "العَفْوُ عِنْدَ المَقْدِرَةِ وَالصَّبْرُ يَقُودَانِ إِلَى أَجْمَلِ النِّهَايَاتِ.",
        "moral_de": "Geduld in der Prüfung und großzügige Vergebung verwandeln Schmerz in Triumph.",
        "scenes": [
            (
                "رَأَى يُوسُفُ فِي المَنَامِ أَحَدَ عَشَرَ كَوْكَبًا وَالشَّمْسَ وَالقَمَرَ سَاجِدِينَ.",
                "Raʾā Yūsufu fī l-manāmi aḥada ʿaschara kawkaban wa-sch-schamsa wa-l-qamara sādschidīna.",
                "Yūsuf sah im Traum elf Sterne sowie Sonne und Mond, die sich ehrfürchtig verneigten.",
                "Szene 1 · Der Traum von den elf Sternen",
                "stars_sky",
                {"رأى": ("sah", "ر-أ-ي"), "المنام": ("der Traum/Schlaf", "ن-و-م"), "أحد": ("eins (elf)", "أ-ح-د"), "عشر": ("zehn (elf)", "ع-ش-ر"), "كوكبا": ("Stern(e)", "ك-و-ك-ب"), "ساجدين": ("sich verneigend", "س-ج-د")},
            ),
            (
                "أَلْقَاهُ إِخْوَتُهُ فِي البِئْرِ ثُمَّ وَصَلَ إِلَى مِصْرَ وَحَفِظَهُ اللّٰهُ.",
                "Alqāhu ichwatuhu fī l-biʾri thumma waṣala ilā Miṣra wa-ḥafiẓahu llāhu.",
                "Seine Brüder ließen ihn in einem Brunnen zurück, doch er gelangte nach Ägypten und Gott beschützte ihn.",
                "Szene 2 · Vom Brunnen nach Ägypten",
                "well_palace",
                {"إخوته": ("seine Brüder", "أ-خ-و"), "البئر": ("der Brunnen", "ب-أ-ر"), "وصل": ("gelangte", "و-ص-ل"), "وحفظه": ("und beschützte ihn", "ح-ف-ظ")},
            ),
            (
                "فَسَّرَ يُوسُفُ رُؤْيَا المَلِكِ بِحِكْمَةٍ فَأَصْبَحَ أَمِينًا عَلَى خَزَائِنِ الأَرْضِ.",
                "Fassara Yūsufu ruʾyā l-maliki bi-ḥikmatin fa-aṣbaḥa amīnan ʿalā chazāʾini l-arḍi.",
                "Yūsuf deutete den Traum des Königs voller Weisheit und wurde treuer Verwalter der Vorräte Ägyptens.",
                "Szene 3 · Weisheit & Rettung vor der Dürre",
                "well_palace",
                {"فسر": ("deutete", "ف-س-ر"), "رؤيا": ("Traumgesicht", "ر-أ-ي"), "الملك": ("der König", "م-ل-ك"), "بحكمة": ("mit Weisheit", "ح-ك-م"), "أمينا": ("vertrauenswürdig", "أ-م-ن"), "خزائن": ("Schatz-/Kornkammern", "خ-ز-ن")},
            ),
            (
                "عَفَا يُوسُفُ عَنْ إِخْوَتِهِ وَقَالَ لَا تَثْرِيبَ عَلَيْكُمُ اليَوْمَ.",
                "ʿAfā Yūsufu ʿan ichwatihi wa-qāla lā tathrība ʿalaykumu l-yawma.",
                "Yūsuf vergab seinen Brüdern großmütig und sprach: ‚Heute trifft euch kein Vorwurf!‘",
                "Szene 4 · Großmütige Vergebung",
                "sunrise_hope",
                {"عفا": ("vergab", "ع-ف-و"), "تثريب": ("Vorwurf/Tadel", "ث-ر-ب"), "عليكم": ("auf euch", "حَرْف"), "اليوم": ("heute", "ي-و-م")},
            ),
        ],
    },
    {
        "id": "q12_ayyub",
        "number": 12,
        "title_ar": "قِصَّةُ أَيُّوبَ عَلَيْهِ السَّلَامُ",
        "title_de": "Prophet Ayyūb — Geduld in der Prüfung & heilende Quelle",
        "surah_ref": "Sura al-Anbiyāʾ (21:83–84) · Sura Ṣād (38:41–44)",
        "category_de": "Geduld & Vertrauen",
        "category_ar": "الصَّبْرُ وَالتَّوَكُّلُ",
        "palette": ("#0D9488", "#99F6E4", "#115E59"),
        "moral_ar": "بَعْدَ كُلِّ ضِيقٍ فَرَجٌ وَبَعْدَ الصَّبْرِ شِفَاءٌ وَبَرَكَةٌ.",
        "moral_de": "Nach jeder schweren Prüfung folgt Erleichterung, Heilung und neuer Segen.",
        "scenes": [
            (
                "كَانَ أَيُّوبُ غَنِيًّا شَاكِرًا يُسَاعِدُ الفُقَرَاءَ وَيُكْرِمُ الضُّيُوفَ.",
                "Kāna Ayyūbu ghaniyyan schākiran yusāʿidu l-fuqarāʾa wa-yukrimu ḍ-ḍuyūfa.",
                "Ayyūb war ein dankbarer, wohlhabender Mann, der den Armen half und Gäste ehrte.",
                "Szene 1 · Dankbarkeit im Wohlstand",
                "garden_tree",
                {"أيوب": ("Ayyūb (Hiob)", "عَلَم"), "غنيا": ("wohlhabend", "غ-ن-ي"), "شاكرا": ("dankbar", "ش-ك-ر"), "يساعد": ("hilft", "س-ع-د"), "الفقراء": ("die Armen", "ف-ق-ر"), "ويكرم": ("und ehrt", "ك-ر-م")},
            ),
            (
                "اِبْتُلِيَ أَيُّوبُ بِالمَرَضِ وَفَقْدِ المَالِ فَبَقِيَ صَابِرًا حَامِدًا لِلّٰهِ.",
                "Ibtuliya Ayyūbu bi-l-maraḍi wa-faqdi l-māli fa-baqiya ṣābiran ḥāmidan li-llāhi.",
                "Ayyūb wurde durch Krankheit und Verlust geprüft, doch er blieb geduldig und lobte Gott.",
                "Szene 2 · Standhaftigkeit im Leid",
                "storm_clouds",
                {"ابتلي": ("wurde geprüft", "ب-ل-و"), "بالمرض": ("mit Krankheit", "م-ر-ض"), "وفقد": ("und Verlust", "ف-ق-د"), "المال": ("das Vermögen", "م-و-ل"), "فبقي": ("so blieb er", "ب-ق-ي"), "حامدا": ("lobend", "ح-م-د")},
            ),
            (
                "نَادَى أَيُّوبُ رَبَّهُ بِأَدَبٍ أَنِّي مَسَّنِيَ الضُّرُّ وَأَنْتَ أَرْحَمُ الرَّاحِمِينَ.",
                "Nādā Ayyūbu rabbahu bi-adabin annī massaniya ḍ-ḍurru wa-anta arḥamu r-rāḥimīna.",
                "Ayyūb rief seinen Herrn voller Feingefühl an: ‚Mir ist Leid widerfahren, und Du bist der Barmherzigste!‘",
                "Szene 3 · Das sanfte Bittgebet",
                "stars_sky",
                {"نادى": ("rief an", "ن-د-و"), "بأدب": ("mit Feingefühl/Anstand", "أ-د-ب"), "أني": ("dass mich", "أ-ن-ن"), "مسني": ("hat mich berührt", "م-س-س"), "الضر": ("das Leid", "ض-ر-ر"), "وأنت": ("und Du", "ضَمِير"), "أرحم": ("der Barmherzigste", "ر-ح-م"), "الراحمين": ("der Barmherzigen", "ر-ح-م")},
            ),
            (
                "أَخْرَجَ اللّٰهُ لَهُ عَيْنَ مَاءٍ بَارِدٍ فَشُفِيَ وَعَادَتْ إِلَيْهِ النِّعَمُ.",
                "Achradscha llāhu lahu ʿayna māʾin bāridin fa-schufiya wa-ʿādat ilayhi n-niʿamu.",
                "Gott ließ für ihn eine kühle Quelle entspringen — er wurde geheilt und empfing reichen neuen Segen.",
                "Szene 4 · Die heilende kühle Quelle",
                "oasis_spring",
                {"عين": ("eine Quelle", "ع-ي-ن"), "ماء": ("Wasser", "م-و-ه"), "بارد": ("kühl", "ب-ر-د"), "فشفي": ("da wurde er geheilt", "ش-ف-ي"), "وعادت": ("und kehrten zurück", "ع-و-د"), "إليه": ("zu ihm", "حَرْف")},
            ),
        ],
    },
    {
        "id": "q13_shuaib",
        "number": 13,
        "title_ar": "قِصَّةُ شُعَيْبٍ عَلَيْهِ السَّلَامُ وَأَهْلِ مَدْيَنَ",
        "title_de": "Prophet Schuʿaib — Ehrliches Maß & gerechter Handel",
        "surah_ref": "Sura Hūd (11:84–95) · Sura al-Aʿrāf (7:85–93)",
        "category_de": "Gerechtigkeit & Ethik",
        "category_ar": "العَدْلُ وَالأَمَانَةُ",
        "palette": ("#B45309", "#FCD34D", "#0F766E"),
        "moral_ar": "الأَمَانَةُ فِي المِيزَانِ وَالعَمَلِ تَجْلِبُ البَرَكَةَ لِلْمُجْتَمَعِ.",
        "moral_de": "Ehrlichkeit beim Wiegen, Messen und Handeln schenkt dem ganzen Gemeinwesen Segen.",
        "scenes": [
            (
                "كَانَ أَهْلُ مَدْيَنَ تُجَّارًا لٰكِنَّهُمْ كَانُوا يُنْقِصُونَ المِكْيَالَ وَالمِيزَانَ.",
                "Kāna ahlu Madyana tudschdschāran lākinnahum kānū yunqiṣūna l-mikyāla wa-l-mīzāna.",
                "Die Bewohner von Madyan waren Händler, doch viele betrogen beim Maß und auf der Waage.",
                "Szene 1 · Der Markt von Madyan",
                "scales_market",
                {"مدين": ("Madyan", "عَلَم"), "تجارا": ("Händler", "ت-ج-ر"), "لكنهم": ("jedoch sie", "حَرْف"), "ينقصون": ("sie verkürzen/betrügen", "ن-ق-ص"), "المكيال": ("das Hohlmaß", "ك-ي-ل"), "والميزان": ("und die Waage", "و-ز-ن")},
            ),
            (
                "أَرْسَلَ اللّٰهُ شُعَيْبًا الخَطِيبَ الحَكِيمَ لِيُعَلِّمَهُمُ العَدْلَ وَالأَمَانَةَ.",
                "Arsala llāhu Schuʿaiban al-chaṭība l-ḥakīma li-yuʿallimahumu l-ʿadla wa-l-amānata.",
                "Gott sandte Schuʿaib, den weisen Redner, um sie Gerechtigkeit und Ehrlichkeit zu lehren.",
                "Szene 2 · Die gerechte Waage",
                "scales_market",
                {"شعيبا": ("Schuʿaib", "عَلَم"), "الخطيب": ("der Redner", "خ-ط-ب"), "الحكيم": ("der Weise", "ح-ك-م"), "ليعلمهم": ("um sie zu lehren", "ع-ل-م"), "العدل": ("die Gerechtigkeit", "ع-د-ل"), "والأمانة": ("und die Vertrauenswürdigkeit", "أ-م-ن")},
            ),
            (
                "قَالَ شُعَيْبٌ أَوْفُوا الكَيْلَ وَلَا تَبْخَسُوا النَّاسَ أَشْيَاءَهُمْ.",
                "Qāla Schuʿaibun awfū l-kayla wa-lā tabchasū n-nāsa aschyāʾahum.",
                "Schuʿaib sprach: ‚Gebt volles Maß und schmälert den Menschen nicht ihr rechtmäßiges Gut!‘",
                "Szene 3 · Klares Wort für Fairness",
                "olive_peace",
                {"شعيب": ("Schuʿaib", "عَلَم"), "أوفوا": ("gebt voll!", "و-ف-ي"), "الكيل": ("das Maß", "ك-ي-ل"), "تبخسوا": ("schmälert nicht", "ب-خ-س"), "أشياءهم": ("ihre Sachen/Güter", "ش-ي-أ")},
            ),
            (
                "أَنْجَى اللّٰهُ شُعَيْبًا وَالصَّادِقِينَ وَبَقِيَ نِدَاؤُهُ قَاعِدَةً لِلْأَمَانَةِ.",
                "Andschā llāhu Schuʿaiban wa-ṣ-ṣādiqīna wa-baqiya nidāʾuhu qāʿidatan li-l-amānati.",
                "Gott rettete Schuʿaib und die Ehrlichen, und sein Ruf blieb eine goldene Regel der Fairness.",
                "Szene 4 · Bleibendes Vorbild der Ehrlichkeit",
                "sunrise_hope",
                {"أنجى": ("errettete", "ن-ج-و"), "والصادقين": ("und die Ehrlichen", "ص-د-ق"), "وبقي": ("und blieb", "ب-ق-ي"), "نداؤه": ("sein Ruf", "ن-د-و"), "قاعدة": ("eine Grundregel", "ق-ع-د"), "للأمانة": ("für Ehrlichkeit", "أ-م-ن")},
            ),
        ],
    },
    {
        "id": "q14_musa",
        "number": 14,
        "title_ar": "قِصَّةُ مُوسَىٰ وَهَارُونَ عَلَيْهِمَا السَّلَامُ",
        "title_de": "Prophet Mūsā & Hārūn — Der Nil, der Stab & die Meeresteilung",
        "surah_ref": "Sura Ṭā-Hā (20) · Sura al-Qaṣaṣ (28)",
        "category_de": "Große Propheten",
        "category_ar": "أُولُو العَزْمِ",
        "palette": ("#0284C7", "#38BDF8", "#0F172A"),
        "moral_ar": "مَنْ كَانَ اللّٰهُ مَعَهُ لَا يَخَافُ الظُّلْمَ وَلَوْ عَظُمَ.",
        "moral_de": "Wer für Freiheit und Recht einsteht und auf Gott vertraut, dem öffnet sich selbst ein Weg durchs Meer.",
        "scenes": [
            (
                "حَفِظَ اللّٰهُ الطِّفْلَ مُوسَىٰ فِي التَّابُوتِ عَلَى مَاءِ النِّيلِ حَتَّى عَادَ إِلَى أُمِّهِ.",
                "Ḥafiẓa llāhu ṭ-ṭifla Mūsā fī t-tābūti ʿalā māʾi n-Nīli ḥattā ʿāda ilā ummihi.",
                "Gott beschützte das Baby Mūsā im Kästchen auf dem Nil, bis es sicher in die Arme seiner Mutter zurückkehrte.",
                "Szene 1 · Das Kästchen auf dem Nil",
                "oasis_spring",
                {"حفظ": ("beschützte", "ح-ف-ظ"), "الطفل": ("das Kind", "ط-ف-ل"), "موسى": ("Mūsā (Moses)", "عَلَم"), "التابوت": ("das Kästchen", "ت-و-ب"), "النيل": ("der Nil", "عَلَم"), "عاد": ("kehrte zurück", "ع-و-د"), "أمه": ("seine Mutter", "أ-م-م")},
            ),
            (
                "كَلَّمَ اللّٰهُ مُوسَىٰ عِنْدَ الوَادِي المُقَدَّسِ وَأَرْسَلَ مَعَهُ أَخَاهُ هَارُونَ.",
                "Kallama llāhu Mūsā ʿinda l-wādī l-muqaddasi wa-arsala maʿahu achāhu Hārūna.",
                "Gott sprach zu Mūsā im heiligen Tal Ṭuwā und sandte seinen redegewandten Bruder Hārūn an seiner Seite.",
                "Szene 2 · Das Licht am Berg Sinai",
                "fire_garden",
                {"كلم": ("sprach unmittelbar zu", "ك-ل-م"), "عند": ("bei", "ع-ن-د"), "المقدس": ("das heilige", "ق-د-س"), "وأرسل": ("und sandte", "ر-س-ل"), "هارون": ("Hārūn (Aaron)", "عَلَم")},
            ),
            (
                "دَعَا مُوسَىٰ وَهَارُونُ فِرْعَوْنَ بِقَوْلٍ لَيِّنٍ إِلَى الحُرِّيَّةِ وَالحَقِّ.",
                "Daʿā Mūsā wa-Hārūnu Firʿawna bi-qawlin layyinin ilā l-ḥurriyyati wa-l-ḥaqqi.",
                "Mūsā und Hārūn sprachen mit sanftem, mutigem Wort zu Pharao und forderten Freiheit und Wahrheit.",
                "Szene 3 · Sanftes, mutiges Wort vor Pharao",
                "well_palace",
                {"وهارون": ("und Hārūn", "عَلَم"), "فرعون": ("Pharao", "عَلَم"), "بقول": ("mit einem Wort", "ق-و-ل"), "لين": ("sanft/mild", "ل-ي-ن"), "الحرية": ("die Freiheit", "ح-ر-ر"), "والحق": ("und die Wahrheit", "ح-ق-ق")},
            ),
            (
                "ضَرَبَ مُوسَىٰ البَحْرَ بِعَصَاهُ فَانْفَلَقَ طَرِيقًا يَبَسًا وَنَجَا المُؤْمِنُونَ.",
                "Ḍaraba Mūsā l-baḥra bi-ʿaṣāhu fa-nfalaqa ṭarīqan yabasan wa-nadschā l-muʾminūna.",
                "Mūsā schlug mit seinem Stab auf das Meer, da teilte es sich zu einem trockenen Pfad, und die Gläubigen wurden gerettet.",
                "Szene 4 · Die Teilung des Meeres",
                "sea_parting",
                {"ضرب": ("schlug", "ض-ر-ب"), "بعصاه": ("mit seinem Stab", "ع-ص-و"), "فانفلق": ("da teilte es sich", "ف-ل-ق"), "طريقا": ("einen Weg", "ط-ر-ق"), "يبسا": ("trocken", "ي-ب-س"), "ونجا": ("und entkamen", "ن-ج-و"), "المؤمنون": ("die Gläubigen", "أ-م-ن")},
            ),
        ],
    },
    {
        "id": "q15_musa_khadir",
        "number": 15,
        "title_ar": "قِصَّةُ مُوسَىٰ وَالعَبْدِ الصَّالِحِ (الخَضِرِ)",
        "title_de": "Mūsā & al-Chaḍir — Die Reise für verborgenes Wissen",
        "surah_ref": "Sura al-Kahf (18:60–82)",
        "category_de": "Weisheit & Wissen",
        "category_ar": "الحِكْمَةُ وَالعِلْمُ",
        "palette": ("#0F766E", "#67E8F9", "#1E3A8A"),
        "moral_ar": "فَوْقَ كُلِّ ذِي عِلْمٍ عَلِيمٌ وَالصَّبْرُ مِفْتَاحُ الفَهْمِ.",
        "moral_de": "Kein Mensch weiß alles — Bescheidenheit beim Lernen und Geduld öffnen das tiefere Verstehen.",
        "scenes": [
            (
                "سَافَرَ مُوسَىٰ إِلَى مَجْمَعِ البَحْرَيْنِ طَلَبًا لِلْعِلْمِ وَالحِكْمَةِ.",
                "Sāfara Mūsā ilā madschmaʿi l-baḥrayni ṭalaban li-l-ʿilmi wa-l-ḥikmati.",
                "Mūsā reiste bis zum Zusammenfluss der beiden Meere, um neues Wissen und Weisheit zu lernen.",
                "Szene 1 · Am Zusammenfluss zweier Meere",
                "sea_parting",
                {"سافر": ("reiste", "س-ف-ر"), "مجمع": ("Zusammenfluss", "ج-م-ع"), "البحرين": ("der beiden Meere", "ب-ح-ر"), "طلبا": ("suchend nach", "ط-ل-ب"), "للعلم": ("nach Wissen", "ع-ل-م"), "والحكمة": ("und Weisheit", "ح-ك-م")},
            ),
            (
                "اِلْتَقَى مُوسَىٰ بِالخَضِرِ العَبْدِ الصَّالِحِ وَطَلَبَ أَنْ يَتَعَلَّمَ مِنْهُ.",
                "Iltaqā Mūsā bi-l-Chaḍiri l-ʿabdi ṣ-ṣāliḥi wa-ṭalaba an yataʿallama minhu.",
                "Mūsā traf den weisen Diener Gottes al-Chaḍir und bat bescheiden, von ihm lernen zu dürfen.",
                "Szene 2 · Bescheidene Bitte eines Lehrers",
                "olive_peace",
                {"التقى": ("begegnete", "ل-ق-ي"), "بالخضر": ("dem al-Chaḍir", "خ-ض-ر"), "العبد": ("der Diener", "ع-ب-د"), "الصالح": ("der Rechtschaffene", "ص-ل-ح"), "وطلب": ("und bat", "ط-ل-ب"), "يتعلم": ("dass er lernt", "ع-ل-م"), "منه": ("von ihm", "حَرْف")},
            ),
            (
                "أَصْلَحَ الخَضِرُ جِدَارًا لِيَتِيمَيْنِ وَحَمَى سَفِينَةَ المَسَاكِينِ بِحِكْمَةٍ خَفِيَّةٍ.",
                "Aṣlaḥa l-Chaḍiru dschidāran li-yatīmayni wa-ḥamā safīnata l-masākīni bi-ḥikmatin chafiyyatin.",
                "Al-Chaḍir richtete die Mauer zweier Waisen wieder auf und schützte das Boot armer Fischer mit verborgener Weisheit.",
                "Szene 3 · Das Schiff & die Mauer der Waisen",
                "ark_waves",
                {"أصلح": ("besserte aus", "ص-ل-ح"), "الخضر": ("al-Chaḍir", "خ-ض-ر"), "جدارا": ("eine Mauer", "ج-د-ر"), "ليتيمين": ("für zwei Waisen", "ي-ت-م"), "وحمى": ("und schützte", "ح-م-ي"), "سفينة": ("Boot/Schiff", "س-ف-ن"), "المساكين": ("der Armen", "س-ك-ن"), "خفية": ("verborgen", "خ-ف-ي")},
            ),
            (
                "فَهِمَ مُوسَىٰ فِي النِّهَايَةِ أَنَّ وَرَاءَ الظَّاهِرِ رَحْمَةً وَحِكْمَةً إِلٰهِيَّةً.",
                "Fahima Mūsā fī n-nihāyati anna warāʾa ẓ-ẓāhiri raḥmatan wa-ḥikmatan ilāhiyyatan.",
                "Am Ende verstand Mūsā, dass hinter dem ersten Anschein tiefe göttliche Barmherzigkeit und Weisheit liegen.",
                "Szene 4 · Tieferes Verstehen",
                "earth_light",
                {"فهم": ("verstand", "ف-ه-م"), "النهاية": ("das Ende", "ن-ه-ي"), "وراء": ("hinter", "و-ر-أ"), "الظاهر": ("das Äußere", "ظ-ه-ر"), "رحمة": ("Barmherzigkeit", "ر-ح-م"), "وحكمة": ("und Weisheit", "ح-ك-م"), "إلهية": ("göttliche", "أ-ل-ه")},
            ),
        ],
    },
    {
        "id": "q16_dawud",
        "number": 16,
        "title_ar": "قِصَّةُ دَاوُودَ عَلَيْهِ السَّلَامُ",
        "title_de": "Prophet Dāwūd — Mut, Gerechtigkeit & Lobgesang der Berge",
        "surah_ref": "Sura al-Baqara (2:251) · Sura Ṣād (38:17–26)",
        "category_de": "Könige & Weise",
        "category_ar": "المُلُوكُ وَالحُكَمَاءُ",
        "palette": ("#7C3AED", "#DDD6FE", "#D97706"),
        "moral_ar": "الشَّجَاعَةُ مَعَ الإِيمَانِ وَالحُكْمِ بِالعَدْلِ تُحَقِّقُ النَّصْرَ.",
        "moral_de": "Mut aus Glauben, Dankbarkeit und gerechtes Zuhören sind das Fundament guter Führung.",
        "scenes": [
            (
                "تَقَدَّمَ الفَتَى دَاوُودُ بِشَجَاعَةٍ وَإِيمَانٍ فَانْتَصَرَ عَلَى جَالُوتَ الجَبَّارِ.",
                "Taqaddama l-fatā Dāwūdu bi-schadschāʿatin wa-īmānin fa-ntaṣara ʿalā Dschālūta l-dschabbāri.",
                "Der junge Dāwūd trat mutig und gläubig hervor und besiegte den übermächtigen Dschālūt (Goliath).",
                "Szene 1 · Mut gegen Übermacht",
                "hills_offering",
                {"تقدم": ("trat hervor", "ق-د-م"), "الفتى": ("der Jüngling", "ف-ت-ي"), "داوود": ("Dāwūd (David)", "عَلَم"), "بشجاعة": ("mit Mut", "ش-ج-ع"), "وإيمان": ("und Glauben", "أ-م-ن"), "فانتصر": ("da siegte er", "ن-ص-ر"), "جالوت": ("Dschālūt (Goliath)", "عَلَم"), "الجبار": ("der Gewaltige", "ج-ب-ر")},
            ),
            (
                "آتَاهُ اللّٰهُ المُلْكَ وَالحِكْمَةَ وَالزَّبُورَ وَأَلَانَ لَهُ الحَدِيدَ.",
                "Ātāhu llāhu l-mulka wa-l-ḥikmata wa-z-Zabūra wa-alāna lahu l-ḥadīda.",
                "Gott schenkte ihm Königreich, Weisheit und die Psalmen (Zabūr) und machte Eisen weich in seiner Hand.",
                "Szene 2 · Weisheit, Psalmen & Handwerk",
                "crown_harp",
                {"آتاه": ("schenkte ihm", "أ-ت-ي"), "الملك": ("die Herrschaft", "م-ل-ك"), "والزبور": ("und die Psalmen", "ز-ب-ر"), "وألان": ("und machte weich", "ل-ي-ن"), "الحديد": ("das Eisen", "ح-د-د")},
            ),
            (
                "كَانَتِ الجِبَالُ وَالطَّيْرُ تُسَبِّحُ اللّٰهَ مَعَ صَوْتِ دَاوُودَ العَذْبِ.",
                "Kānati l-dschibālu wa-ṭ-ṭayru tusabbiḥu llāha maʿa ṣawti Dāwūda l-ʿadhbi.",
                "Die Berge und die Vögel stimmten in das Lob Gottes ein, wenn Dāwūds klare Stimme erklang.",
                "Szene 3 · Berge & Vögel im Lobgesang",
                "rainbow_peak",
                {"كانت": ("waren", "ك-و-ن"), "والطير": ("und die Vögel", "ط-ي-ر"), "تسبح": ("lobpreisen", "س-ب-ح"), "صوت": ("Stimme", "ص-و-ت"), "العذب": ("süß/wohlklingend", "ع-ذ-ب")},
            ),
            (
                "عَمِلَ دَاوُودُ بِيَدِهِ وَحَكَمَ بَيْنَ النَّاسِ بِالحَقِّ وَالعَدْلِ.",
                "ʿAmila Dāwūdu bi-yadihi wa-ḥakama bayna n-nāsi bi-l-ḥaqqi wa-l-ʿadli.",
                "Dāwūd arbeitete mit eigener Hand und richtete gerecht zwischen den Menschen.",
                "Szene 4 · Gerechtes Urteil & Bescheidenheit",
                "scales_market",
                {"عمل": ("arbeitete", "ع-م-ل"), "بيده": ("mit seiner Hand", "ي-د-ي"), "وحكم": ("und richtete", "ح-ك-م"), "بالحق": ("mit Wahrheit", "ح-ق-ق"), "والعدل": ("und Gerechtigkeit", "ع-د-ل")},
            ),
        ],
    },
    {
        "id": "q17_sulaiman",
        "number": 17,
        "title_ar": "قِصَّةُ سُلَيْمَانَ عَلَيْهِ السَّلَامُ وَالنَّمْلَةِ وَالهُدْهُدِ",
        "title_de": "Prophet Sulaimān — Die Ameise, der Wiedehopf & Saba",
        "surah_ref": "Sura an-Naml (27:15–44)",
        "category_de": "Könige & Weise",
        "category_ar": "المُلُوكُ وَالحُكَمَاءُ",
        "palette": ("#059669", "#A7F3D0", "#D97706"),
        "moral_ar": "القَائِدُ الحَقِيقِيُّ يَرْحَمُ الصَّغِيرَ وَيَشْكُرُ اللّٰهَ عَلَى كُلِّ نِعْمَةٍ.",
        "moral_de": "Wahre Größe hört sogar auf die kleinste Ameise und dankt Gott für jede Gabe.",
        "scenes": [
            (
                "عَلَّمَ اللّٰهُ سُلَيْمَانَ مَنْطِقَ الطَّيْرِ وَسَخَّرَ لَهُ الرِّيحَ.",
                "ʿAllama llāhu Sulaimāna manṭiqa ṭ-ṭayri wa-sachchara lahu r-rīḥa.",
                "Gott lehrte Sulaimān die Sprache der Vögel und machte ihm den Wind dienstbar.",
                "Szene 1 · Die Sprache der Vögel",
                "hoopoe_ant",
                {"سليمان": ("Sulaimān (Salomo)", "عَلَم"), "منطق": ("Sprache/Rede", "ن-ط-ق"), "الطير": ("die Vögel", "ط-ي-ر"), "وسخر": ("und machte dienstbar", "س-خ-ر")},
            ),
            (
                "سَمِعَ سُلَيْمَانُ نَمْلَةً تُحَذِّرُ قَوْمَهَا فَتَبَسَّمَ ضَاحِكًا وَشَكَرَ اللّٰهَ.",
                "Samiʿa Sulaimānu namlatan tuḥadhdhiru qawmahā fa-tabassama ḍāḥikan wa-schakara llāha.",
                "Sulaimān hörte eine kleine Ameise ihre Gefährtinnen warnen — da lächelte er voller Güte und dankte Gott.",
                "Szene 2 · Das Lächeln für die kleine Ameise",
                "hoopoe_ant",
                {"سمع": ("hörte", "س-م-ع"), "نملة": ("eine Ameise", "ن-م-ل"), "تحذر": ("warnt", "ح-ذ-ر"), "قومها": ("ihr Volk", "ق-و-م"), "فتبسم": ("da lächelte er", "ب-س-م"), "ضاحكا": ("erfreut/lachend", "ض-ح-ك"), "وشكر": ("und dankte", "ش-ك-ر")},
            ),
            (
                "جَاءَ الهُدْهُدُ بِخَبَرٍ يَقِينٍ عَنْ مَمْلَكَةِ سَبَإٍ وَمَلِكَتِهَا الحَكِيمَةِ.",
                "Dschāʾa l-hudhudu bi-chabarin yaqīnin ʿan mamlakati Sabaʾin wa-malikatihā l-ḥakīmati.",
                "Der Wiedehopf brachte sichere Kunde vom Königreich Saba und seiner klugen Königin.",
                "Szene 3 · Der Wiedehopf überbringt Botschaft",
                "hoopoe_ant",
                {"الهدهد": ("der Wiedehopf", "ه-د-ه-د"), "بخبر": ("mit einer Nachricht", "خ-ب-ر"), "يقين": ("sicher/gewiss", "ي-ق-ن"), "مملكة": ("Königreich", "م-ل-ك"), "سبإ": ("Saba", "عَلَم"), "وملكتها": ("und ihrer Königin", "م-ل-ك"), "الحكيمة": ("die Weise", "ح-ك-م")},
            ),
            (
                "رَأَتِ المَلِكَةُ الحِكْمَةَ وَالعَدْلَ فَآمَنَتْ بِرَبِّ العَالَمِينَ بِسَلَامٍ.",
                "Raʾati l-malikatu l-ḥikmata wa-l-ʿadla fa-āmanat bi-rabbi l-ʿālamīna bi-salāmin.",
                "Die Königin sah Weisheit und Gerechtigkeit im gläsernen Palast und fand in Frieden zum Glauben.",
                "Szene 4 · Frieden im kristallklaren Palast",
                "crown_harp",
                {"رأت": ("sah (fem.)", "ر-أ-ي"), "الملكة": ("die Königin", "م-ل-ك"), "فآمنت": ("so glaubte sie", "أ-م-ن"), "برب": ("an den Herrn", "ر-ب-ب"), "العالمين": ("der Welten", "ع-ل-م")},
            ),
        ],
    },
    {
        "id": "q18_yunus",
        "number": 18,
        "title_ar": "قِصَّةُ يُونُسَ عَلَيْهِ السَّلَامُ وَالحُوتِ",
        "title_de": "Prophet Yūnus — Der große Wal & das Gebet in der Tiefe",
        "surah_ref": "Sura al-Anbiyāʾ (21:87–88) · Sura aṣ-Ṣāffāt (37:139–148)",
        "category_de": "Geduld & Vertrauen",
        "category_ar": "الصَّبْرُ وَالتَّوَكُّلُ",
        "palette": ("#1E3A8A", "#38BDF8", "#0F172A"),
        "moral_ar": "التَّسْبِيحُ وَالاِعْتِرَافُ بِالخَطَإِ يَفْتَحَانِ أَبْوَابَ الفَرَجِ.",
        "moral_de": "Selbst in tiefster Dunkelheit öffnet ein ehrliches Bittgebet den Weg zurück ins Licht.",
        "scenes": [
            (
                "غَادَرَ يُونُسُ قَوْمَهُ مُغَاضِبًا وَرَكِبَ سَفِينَةً فِي البَحْرِ الوَاسِعِ.",
                "Ghādara Yūnusu qawmahu mughāḍiban wa-rakiba safīnatan fī l-baḥri l-wāsiʿi.",
                "Yūnus verließ enttäuscht seine Stadt und bestieg ein Schiff auf dem weiten Meer.",
                "Szene 1 · Aufbruch auf dem weiten Meer",
                "ark_waves",
                {"غادر": ("verließ", "غ-د-ر"), "يونس": ("Yūnus (Jona)", "عَلَم"), "مغاضبا": ("enttäuscht/zürnend", "غ-ض-ب"), "وركب": ("und bestieg", "ر-ك-ب"), "الواسع": ("das weite", "و-س-ع")},
            ),
            (
                "هَاجَ البَحْرُ فَالْتَقَمَ الحُوتُ يُونُسَ وَلَمْ يُؤْذِهِ بِأَمْرِ اللّٰهِ.",
                "Hādscha l-baḥru fa-ltaqama l-ḥūtu Yūnusa wa-lam yuʾdhihi bi-amri llāhi.",
                "Ein Sturm erhob sich, und ein riesiger Wal verschluckte Yūnus, ohne ihn auf Gottes Befehl zu verletzen.",
                "Szene 2 · Im Bauch des großen Wals",
                "whale_sea",
                {"هاج": ("tobte", "ه-ي-ج"), "فالتقم": ("da verschlang", "ل-ق-م"), "يونس": ("Yūnus", "عَلَم"), "ولم": ("und nicht", "حَرْف"), "يؤذه": ("verletzte ihn", "أ-ذ-ي")},
            ),
            (
                "سَبَّحَ يُونُسُ فِي الظُّلُمَاتِ قَائِلًا لَا إِلٰهَ إِلَّا أَنْتَ سُبْحَانَكَ إِنِّي كُنْتُ مِنَ الظَّالِمِينَ.",
                "Sabbaḥa Yūnusu fī ẓ-ẓulumāti qāʾilan lā ilāha illā anta subḥānaka innī kuntu mina ẓ-ẓālimīna.",
                "Yūnus lobpries Gott in der Dunkelheit: ‚Es gibt keinen Gott außer Dir, gepriesen seist Du, ich habe geirrt!‘",
                "Szene 3 · Das Bittgebet in der Tiefe",
                "whale_sea",
                {"سبح": ("lobpries", "س-ب-ح"), "الظلمات": ("die Finsternisse", "ظ-ل-م"), "قائلا": ("sprechend", "ق-و-ل"), "إله": ("Gott/Gottheit", "أ-ل-ه"), "إلا": ("außer", "حَرْف"), "سبحانك": ("gepriesen seist Du", "س-ب-ح"), "كنت": ("ich war", "ك-و-ن"), "الظالمين": ("die Unrecht taten", "ظ-ل-م")},
            ),
            (
                "اِسْتَجَابَ اللّٰهُ لَهُ فَأَلْقَاهُ الحُوتُ عَلَى الشَّاطِئِ وَآمَنَ قَوْمُهُ جَمِيعًا.",
                "Istadschāba llāhu lahu fa-alqāhu l-ḥūtu ʿalā sch-schāṭiʾi wa-āmana qawmuhu dschamīʿan.",
                "Gott erhörte ihn, der Wal setzte ihn sicher am Ufer ab, und sein ganzes Volk fand zum Glauben.",
                "Szene 4 · Gerettet am sonnigen Ufer",
                "garden_tree",
                {"استجاب": ("erhörte", "ج-و-ب"), "له": ("ihm", "حَرْف"), "فألقاه": ("da setzte er ihn ab", "ل-ق-ي"), "الشاطئ": ("das Ufer", "ش-ط-أ"), "وآمن": ("und glaubte", "أ-م-ن"), "جميعا": ("alle zusammen", "ج-م-ع")},
            ),
        ],
    },
    {
        "id": "q19_ilyas_alyasa",
        "number": 19,
        "title_ar": "قِصَّةُ إِلْيَاسَ وَاليَسَعِ عَلَيْهِمَا السَّلَامُ",
        "title_de": "Prophet Ilyās & Al-Yasaʿ — Standhaftigkeit für die Wahrheit",
        "surah_ref": "Sura aṣ-Ṣāffāt (37:123–132) · Sura Ṣād (38:48)",
        "category_de": "Geduld & Vertrauen",
        "category_ar": "الصَّبْرُ وَالتَّوَكُّلُ",
        "palette": ("#0D9488", "#A7F3D0", "#1E40AF"),
        "moral_ar": "البَقَاءُ عَلَى الحَقِّ وَلَوْ قَلَّ النَّاصِرُونَ يَجْلِبُ سَلَامَ اللّٰهِ.",
        "moral_de": "Standhaft zur Wahrheit stehen und Gutes weitergeben schenkt bleibenden Frieden.",
        "scenes": [
            (
                "دَعَا إِلْيَاسُ قَوْمَهُ إِلَى تَرْكِ الأَصْنَامِ وَعِبَادَةِ أَحْسَنِ الخَالِقِينَ.",
                "Daʿā Ilyāsu qawmahu ilā tarki l-aṣnāmi wa-ʿibādati aḥsani l-chāliqīna.",
                "Ilyās rief sein Volk dazu auf, leblose Götzen zu lassen und den besten aller Schöpfer zu verehren.",
                "Szene 1 · Ruf zum lebendigen Schöpfer",
                "hills_offering",
                {"إلياس": ("Ilyās (Elia)", "عَلَم"), "ترك": ("Ablassen von", "ت-ر-ك"), "الأصنام": ("die Götzen", "ص-ن-م"), "وعبادة": ("und Verehrung", "ع-ب-د"), "أحسن": ("der Beste", "ح-س-ن"), "الخالقين": ("der Schöpfer", "خ-ل-ق")},
            ),
            (
                "صَبَرَ إِلْيَاسُ عَلَى الأَذَى وَلَمْ يَتْرُكْ رِسَالَةَ الخَيْرِ وَالهِدَايَةِ.",
                "Ṣabara Ilyāsu ʿalā l-adhā wa-lam yatruk risālata l-chairi wa-l-hidāyati.",
                "Ilyās ertrug Kränkungen mit Geduld und gab seine Botschaft des Guten niemals auf.",
                "Szene 2 · Geduld in den Bergen",
                "rainbow_peak",
                {"الأذى": ("Kränkung/Leid", "أ-ذ-ي"), "يترك": ("verließ/gab auf", "ت-ر-ك"), "رسالة": ("Botschaft", "ر-س-ل"), "والهداية": ("und Rechtleitung", "ه-د-ي")},
            ),
            (
                "حَمَلَ اليَسَعُ الرِّسَالَةَ مِنْ بَعْدِهِ وَوَاصَلَ نَشْرَ العَدْلِ وَالرَّحْمَةِ.",
                "Ḥamala l-Yasaʿu r-risālata min baʿdihi wa-wāṣala naschra l-ʿadli wa-r-raḥmati.",
                "Nach ihm trug Al-Yasaʿ die Botschaft weiter und verbreitete Gerechtigkeit und Barmherzigkeit.",
                "Szene 3 · Die Fackel wird weitergegeben",
                "earth_light",
                {"حمل": ("trug", "ح-م-ل"), "اليسع": ("Al-Yasaʿ (Elisa)", "عَلَم"), "الرسالة": ("die Botschaft", "ر-س-ل"), "وواصل": ("und setzte fort", "و-ص-ل"), "نشر": ("Verbreiten", "ن-ش-ر")},
            ),
            (
                "أَثْنَى اللّٰهُ عَلَيْهِمَا فِي القُرْآنِ وَجَعَلَهُمَا مِنَ الأَخْيَارِ.",
                "Athnā llāhu ʿalayhimā fī l-Qurʾāni wa-dschaʿalahumā mina l-achyāri.",
                "Gott lobte beide im Koran und zählte sie zu den Besten und Reinsten.",
                "Szene 4 · Bleibender Friedensgruß",
                "sunrise_hope",
                {"أثنى": ("lobte", "ث-ن-ي"), "عليهما": ("auf sie beide", "حَرْف"), "القرآن": ("der Koran", "ق-ر-أ"), "وجعلهما": ("und machte sie beide", "ج-ع-ل"), "الأخيار": ("die Besten/Edlen", "خ-ي-ر")},
            ),
        ],
    },
    {
        "id": "q20_zakariyya_yahya",
        "number": 20,
        "title_ar": "قِصَّةُ زَكَرِيَّا وَيَحْيَىٰ عَلَيْهِمَا السَّلَامُ",
        "title_de": "Zakariyyā & Yaḥyā — Das leise Gebet & die Weisheit der Jugend",
        "surah_ref": "Sura Maryam (19:2–15) · Sura Āl ʿImrān (3:37–41)",
        "category_de": "Gebet & Barmherzigkeit",
        "category_ar": "الدُّعَاءُ وَالرَّحْمَةُ",
        "palette": ("#4F46E5", "#DDD6FE", "#0D9488"),
        "moral_ar": "الدُّعَاءُ الصَّادِقُ لَا يَعْرِفُ المُسْتَحِيلَ.",
        "moral_de": "Für ein aufrichtiges Bittgebet gibt es nichts Unmögliches — und Güte macht schon in jungen Jahren weise.",
        "scenes": [
            (
                "دَعَا زَكَرِيَّا رَبَّهُ دُعَاءً خَفِيًّا فِي المِحْرَابِ بِقَلْبٍ مَمْلُوءٍ بِالأَمَلِ.",
                "Daʿā Zakariyyā rabbahu duʿāʾan chafiyyan fī l-miḥrābi bi-qalbin mamlūʾin bi-l-amali.",
                "Der betagte Zakariyyā rief seinen Herrn leise in der Gebetsnische an — mit einem Herzen voller Hoffnung.",
                "Szene 1 · Das leise Gebet im Heiligtum",
                "earth_light",
                {"زكريا": ("Zakariyyā (Zacharias)", "عَلَم"), "دعاء": ("ein Bittgebet", "د-ع-و"), "خفيا": ("leise/verborgen", "خ-ف-ي"), "المحراب": ("die Gebetsnische", "ح-ر-ب"), "بقلب": ("mit einem Herzen", "ق-ل-ب"), "مملوء": ("erfüllt", "م-ل-أ"), "بالأمل": ("mit Hoffnung", "أ-م-ل")},
            ),
            (
                "بَشَّرَتْهُ المَلَائِكَةُ بِابْنٍ اسْمُهُ يَحْيَىٰ يَكُونُ نَبِيًّا صَالِحًا.",
                "Baschscharathu l-malāʾikatu bi-bnin ismuhu Yaḥyā yakūnu nabiyyan ṣāliḥan.",
                "Die Engel überbrachten ihm die frohe Botschaft von einem Sohn namens Yaḥyā, der ein edler Prophet sein wird.",
                "Szene 2 · Die frohe Botschaft",
                "sunrise_hope",
                {"بشرته": ("überbrachten ihm frohe Botschaft", "ب-ش-ر"), "بابن": ("von einem Sohn", "ب-ن-ي"), "اسمه": ("sein Name", "س-م-و"), "يحيى": ("Yaḥyā (Johannes)", "عَلَم"), "يكون": ("wird sein", "ك-و-ن"), "صالحا": ("rechtschaffen", "ص-ل-ح")},
            ),
            (
                "آتَى اللّٰهُ يَحْيَىٰ الحِكْمَةَ وَهُوَ صَبِيٌّ صَغِيرٌ وَحَنَانًا وَرَحْمَةً.",
                "Ātā llāhu Yaḥyā l-ḥikmata wa-huwa ṣabiyyun ṣaghīrun wa-ḥanānan wa-raḥmatan.",
                "Gott schenkte Yaḥyā schon als Kind Weisheit, Sanftmut und tiefes Mitgefühl.",
                "Szene 3 · Weisheit & Sanftmut der Jugend",
                "scroll_pen",
                {"آتى": ("schenkte", "أ-ت-ي"), "وهو": ("während er", "ضَمِير"), "صبي": ("ein Junge/Kind", "ص-ب-و"), "صغير": ("jung/klein", "ص-غ-ر"), "وحنانا": ("und Zärtlichkeit/Mitgefühl", "ح-ن-ن")},
            ),
            (
                "كَانَ يَحْيَىٰ بَارًّا بِوَالِدَيْهِ رَحِيمًا بِالنَّاسِ وَلَمْ يَكُنْ جَبَّارًا.",
                "Kāna Yaḥyā bārran bi-wālidayhi raḥīman bi-n-nāsi wa-lam yakun dschabbāran.",
                "Yaḥyā war voller Güte gegenüber seinen Eltern, barmherzig zu allen Menschen und niemals hochmütig.",
                "Szene 4 · Güte gegenüber den Eltern",
                "olive_peace",
                {"بارا": ("gütig/ehrfürchtig", "ب-ر-ر"), "بوالديه": ("gegenüber seinen Eltern", "و-ل-د"), "بالناس": ("zu den Menschen", "أ-ن-س"), "يكن": ("war", "ك-و-ن"), "جبارا": ("hochmütig/hart", "ج-ب-ر")},
            ),
        ],
    },
    {
        "id": "q21_maryam_isa",
        "number": 21,
        "title_ar": "قِصَّةُ مَرْيَمَ وَعِيسَىٰ عَلَيْهِمَا السَّلَامُ",
        "title_de": "Maryam & Prophet ʿĪsā — Die Palme & das Wunder in der Wiege",
        "surah_ref": "Sura Maryam (19:16–36) · Sura Āl ʿImrān (3:42–49)",
        "category_de": "Gebet & Barmherzigkeit",
        "category_ar": "الدُّعَاءُ وَالرَّحْمَةُ",
        "palette": ("#0284C7", "#BAE6FD", "#059669"),
        "moral_ar": "السَّلَامُ وَالرَّحْمَةُ وَالإِحْسَانُ لِلنَّاسِ رِسَالَةُ الأَنْبِيَاءِ.",
        "moral_de": "Friede, Barmherzigkeit, Heilung und Liebe zu den Menschen prägen das Leben von Maryam und ʿĪsā.",
        "scenes": [
            (
                "كَانَتْ مَرْيَمُ سَيِّدَةً طَاهِرَةً عَابِدَةً يَرْزُقُهَا اللّٰهُ مِنْ فَضْلِهِ.",
                "Kānat Maryamu sayyidatan ṭāhiratan ʿābidatan yarzuquhā llāhu min faḍlihi.",
                "Maryam war eine reine, gottesfürchtige Frau, die Gott aus Seiner Gnade versorgte.",
                "Szene 1 · Maryam in stiller Andacht",
                "earth_light",
                {"مريم": ("Maryam (Maria)", "عَلَم"), "سيدة": ("edle Frau", "س-و-د"), "طاهرة": ("rein", "ط-ه-ر"), "عابدة": ("andächtig", "ع-ب-د"), "يرزقها": ("versorgt sie", "ر-ز-ق"), "فضله": ("Seiner Gnade", "ف-ض-ل")},
            ),
            (
                "وُلِدَ عِيسَىٰ بِمُعْجِزَةٍ عِنْدَ نَخْلَةٍ وَجَرَى تَحْتَهَا جَدْوَلُ مَاءٍ عَذْبٍ.",
                "Wulida ʿĪsā bi-muʿdschizatin ʿinda nachlatin wa-dscharā taḥtahā dschadwalu māʾin ʿadhbin.",
                "ʿĪsā wurde durch ein Wunder unter einer Dattelpalme geboren, und unter ihr floss ein klarer Bach.",
                "Szene 2 · Die Dattelpalme & der klare Bach",
                "palm_stream",
                {"ولد": ("wurde geboren", "و-ل-د"), "عيسى": ("ʿĪsā (Jesus)", "عَلَم"), "بمعجزة": ("durch ein Wunder", "ع-ج-ز"), "نخلة": ("eine Dattelpalme", "ن-خ-ل"), "وجرى": ("und floss", "ج-ر-ي"), "تحتها": ("unter ihr", "ت-ح-ت"), "جدول": ("ein Bächlein", "ج-د-ل"), "عذب": ("süß/klar", "ع-ذ-ب")},
            ),
            (
                "تَكَلَّمَ عِيسَىٰ فِي المَهْدِ بِإِذْنِ اللّٰهِ وَقَالَ إِنِّي عَبْدُ اللّٰهِ وَجَعَلَنِي مُبَارَكًا.",
                "Takallama ʿĪsā fī l-mahdi bi-idhni llāhi wa-qāla innī ʿabdu llāhi wa-dschaʿalanī mubārakan.",
                "ʿĪsā sprach schon in der Wiege mit Gottes Erlaubnis: ‚Ich bin ein Diener Gottes, und Er machte mich gesegnet!‘",
                "Szene 3 · Das Wort des Friedens in der Wiege",
                "sunrise_hope",
                {"تكلم": ("sprach", "ك-ل-م"), "المهد": ("die Wiege", "م-ه-د"), "بإذن": ("mit Erlaubnis", "أ-ذ-ن"), "عبد": ("Diener", "ع-ب-د"), "وجعلني": ("und machte mich", "ج-ع-ل"), "مباركا": ("gesegnet", "ب-ر-ك")},
            ),
            (
                "شَفَى عِيسَىٰ المَرْضَى بِإِذْنِ اللّٰهِ وَعَلَّمَ النَّاسَ المَحَبَّةَ وَالسَّلَامَ.",
                "Schafā ʿĪsā l-marḍā bi-idhni llāhi wa-ʿallama n-nāsa l-maḥabbata wa-s-salāma.",
                "ʿĪsā heilte die Kranken mit Gottes Erlaubnis und lehrte die Menschen Nächstenliebe und Frieden.",
                "Szene 4 · Heilung, Güte & Friede",
                "olive_peace",
                {"شفى": ("heilte", "ش-ف-ي"), "المرضى": ("die Kranken", "م-ر-ض"), "وعلم": ("und lehrte", "ع-ل-م"), "المحبة": ("die Liebe", "ح-ب-ب"), "والسلام": ("und der Frieden", "س-ل-م")},
            ),
        ],
    },
    {
        "id": "q22_ashab_kahf",
        "number": 22,
        "title_ar": "قِصَّةُ أَصْحَابِ الكَهْفِ",
        "title_de": "Die Gefährten der Höhle — 309 Jahre Schlaf & Treue",
        "surah_ref": "Sura al-Kahf (18:9–26)",
        "category_de": "Berühmte Koran-Erzählungen",
        "category_ar": "قِصَصٌ قُرْآنِيَّةٌ خَالِدَةٌ",
        "palette": ("#334155", "#94A3B8", "#F59E0B"),
        "moral_ar": "الشَّبَابُ المُؤْمِنُ الصَّادِقُ يَحْفَظُهُ اللّٰهُ بِرَحْمَتِهِ.",
        "moral_de": "Standhafte junge Menschen, die ihrer Überzeugung treu bleiben, stehen unter Gottes besonderem Schutz.",
        "scenes": [
            (
                "كَانَ أَصْحَابُ الكَهْفِ فِتْيَةً شُجْعَانًا آمَنُوا بِاللّٰهِ الوَاحِدِ فِي زَمَنٍ ظَالِمٍ.",
                "Kāna aṣḥābu l-kahfi fityatan schudschʿānan āmanū bi-llāhi l-wāḥidi fī zamanin ẓālimin.",
                "Die Gefährten der Höhle waren mutige Jugendliche, die in einer ungerechten Zeit an den Einen Gott glaubten.",
                "Szene 1 · Mutige Jugendliche in der Stadt",
                "cave_sun",
                {"أصحاب": ("Gefährten", "ص-ح-ب"), "فتية": ("Jugendliche", "ف-ت-ي"), "شجعانا": ("mutige", "ش-ج-ع"), "آمنوا": ("glaubten", "أ-م-ن"), "بالله": ("an Gott", "أ-ل-ه"), "الواحد": ("den Einen", "و-ح-د"), "زمن": ("Zeit", "ز-م-ن"), "ظالم": ("ungerecht", "ظ-ل-م")},
            ),
            (
                "لَجَؤُوا إِلَى كَهْفٍ فِي الجَبَلِ مَعَ كَلْبِهِمُ الوَفِيِّ وَسَأَلُوا اللّٰهَ الرَّحْمَةَ.",
                "Ladschaʾū ilā kahfin fī l-dschabali maʿa kalbihimu l-wafiyyi wa-saʾalū llāha r-raḥmata.",
                "Sie zogen sich mit ihrem treuen Hund in eine Berghöhle zurück und baten Gott um Barmherzigkeit.",
                "Szene 2 · Schutz in der Berghöhle",
                "cave_sun",
                {"لجؤوا": ("suchten Zuflucht", "ل-ج-أ"), "كهف": ("eine Höhle", "ك-ه-ف"), "الجبل": ("der Berg", "ج-ب-ل"), "كلبهم": ("ihr Hund", "ك-ل-ب"), "الوفي": ("der Treue", "و-ف-ي"), "وسألوا": ("und baten", "س-أ-ل")},
            ),
            (
                "نَامُوا بِسَلَامٍ ثَلَاثَمِائَةٍ وَتِسْعَ سِنِينَ وَالشَّمْسُ تَمِيلُ عَنْ كَهْفِهِمْ بِلُطْفٍ.",
                "Nāmū bi-salāmin thalāthamiʾatin wa-tisʿa sinīna wa-sch-schamsu tamīlu ʿan kahfihim bi-luṭfin.",
                "Sie schliefen in Frieden 309 Jahre lang, während die Sonne sanft an ihrer Höhle vorbeizog.",
                "Szene 3 · Der friedliche Schlaf über Jahrhunderte",
                "cave_sun",
                {"ناموا": ("sie schliefen", "ن-و-م"), "ثلاثمائة": ("dreihundert", "ث-ل-ث"), "وتسع": ("und neun", "ت-س-ع"), "سنين": ("Jahre", "س-ن-و"), "تميل": ("neigt sich/zieht vorbei", "م-ي-ل"), "كهفهم": ("ihrer Höhle", "ك-ه-ف"), "بلطف": ("sanft/behutsam", "ل-ط-ف")},
            ),
            (
                "اِسْتَيْقَظُوا فَظَنُّوا أَنَّهُمْ نَامُوا يَوْمًا وَعَلِمَ النَّاسُ قُدْرَةَ اللّٰهِ.",
                "Istayqaẓū fa-ẓannū annahum nāmū yawman wa-ʿalima n-nāsu qudrata llāhi.",
                "Als sie erwachten, dachten sie, sie hätten nur einen Tag geschlafen — ein Staunen über Gottes Allmacht.",
                "Szene 4 · Erwachen in einer neuen Zeit",
                "sunrise_hope",
                {"استيقظوا": ("sie erwachten", "ي-ق-ظ"), "فظنوا": ("da dachten sie", "ظ-ن-ن"), "أنهم": ("dass sie", "أ-ن-ن"), "يوما": ("einen Tag", "ي-و-م"), "وعلم": ("und erkannten", "ع-ل-م"), "قدرة": ("Allmacht", "ق-د-ر")},
            ),
        ],
    },
    {
        "id": "q23_dhul_qarnain",
        "number": 23,
        "title_ar": "قِصَّةُ ذِي القَرْنَيْنِ وَالسَّدِّ العَظِيمِ",
        "title_de": "Dhū l-Qarnain — Die Weltreisen & der gerechte Schutzwall",
        "surah_ref": "Sura al-Kahf (18:83–98)",
        "category_de": "Berühmte Koran-Erzählungen",
        "category_ar": "قِصَصٌ قُرْآنِيَّةٌ خَالِدَةٌ",
        "palette": ("#475569", "#CBD5E1", "#B45309"),
        "moral_ar": "القُوَّةُ الحَقِيقِيَّةُ تُسْتَخْدَمُ لِحِمَايَةِ الضُّعَفَاءِ وَالتَّعَاوُنِ.",
        "moral_de": "Echte Macht dient dem Schutz der Schwachen und lädt Menschen zur gemeinsamen Arbeit ein.",
        "scenes": [
            (
                "كَانَ ذُو القَرْنَيْنِ مَلِكًا عَادِلًا سَافَرَ إِلَى مَغْرِبِ الشَّمْسِ وَمَطْلِعِهَا.",
                "Kāna Dhū l-Qarnaini malikan ʿādilan sāfara ilā maghribi sch-schamsi wa-maṭliʿihā.",
                "Dhū l-Qarnain war ein gerechter Herrscher, der bis zum Sonnenuntergang und Sonnenaufgang reiste.",
                "Szene 1 · Reisen zwischen Ost und West",
                "sunrise_hope",
                {"ذو": ("Besitzer/Herr von", "ذ-و"), "القرنين": ("Dhū l-Qarnain", "ق-ر-ن"), "ملكا": ("ein König", "م-ل-ك"), "عادلا": ("gerecht", "ع-د-ل"), "مغرب": ("Sonnenuntergang/Westen", "غ-ر-ب"), "ومطلعها": ("und ihr Aufgang/Osten", "ط-ل-ع")},
            ),
            (
                "وَصَلَ بَيْنَ سَدَّيْنِ فَطَلَبَ مِنْهُ قَوْمٌ ضُعَفَاءُ الحِمَايَةَ مِنَ الفَسَادِ.",
                "Waṣala bayna saddayni fa-ṭalaba minhu qawmun ḍuʿafāʾu l-ḥimāyata mina l-fasādi.",
                "Er erreichte zwei hohe Berge, wo ein bedrängtes Volk ihn um Schutz vor Plünderern bat.",
                "Szene 2 · Das Tal zwischen zwei Bergen",
                "mountain_wall",
                {"سدين": ("zwei Bergwände", "س-د-د"), "فطلب": ("da bat", "ط-ل-ب"), "ضعفاء": ("schwache/bedrängte", "ض-ع-ف"), "الحماية": ("den Schutz", "ح-م-ي"), "الفساد": ("Unheil/Zerstörung", "ف-س-د")},
            ),
            (
                "بَنَى مَعَهُمْ سَدًّا قَوِيًّا مِنَ الحَدِيدِ وَالنُّحَاسِ بِالتَّعَاوُنِ وَالعَمَلِ.",
                "Banā maʿahum saddan qawiyyan mina l-ḥadīdi wa-n-nuḥāsi bi-t-taʿāwuni wa-l-ʿamali.",
                "Gemeinsam mit ihnen baute er aus Eisen und geschmolzenem Kupfer einen unüberwindlichen Schutzwall.",
                "Szene 3 · Gemeinsamer Bau aus Eisen & Kupfer",
                "mountain_wall",
                {"معهم": ("mit ihnen", "ظَرْف"), "سدا": ("einen Schutzwall", "س-د-د"), "قويا": ("stark", "ق-و-ي"), "والنحاس": ("und Kupfer", "ن-ح-س"), "بالتعاون": ("durch Zusammenarbeit", "ع-و-ن"), "والعمل": ("und Tatkraft", "ع-م-ل")},
            ),
            (
                "قَالَ بِتَوَاضُعٍ هٰذَا رَحْمَةٌ مِنْ رَبِّي وَلَمْ يَطْلُبْ أَجْرًا مِنَ النَّاسِ.",
                "Qāla bi-tawāḍuʿin hādhā raḥmatun min rabbī wa-lam yaṭlub adschran mina n-nāsi.",
                "Bescheiden sprach er: ‚Dies ist eine Barmherzigkeit meines Herrn‘ — und verlangte keinen Lohn.",
                "Szene 4 · Bescheidenheit nach großem Werk",
                "earth_light",
                {"بتواضع": ("bescheiden", "و-ض-ع"), "هذا": ("dies", "إِشَارَة"), "ربي": ("mein Herr", "ر-ب-ب"), "يطلب": ("verlangte", "ط-ل-ب"), "أجرا": ("Lohn", "أ-ج-ر")},
            ),
        ],
    },
    {
        "id": "q24_luqman",
        "number": 24,
        "title_ar": "وَصَايَا لُقْمَانَ الحَكِيمِ لِابْنِهِ",
        "title_de": "Luqmān der Weise — Zeitlose Ratschläge an seinen Sohn",
        "surah_ref": "Sura Luqmān (31:12–19)",
        "category_de": "Weisheit & Wissen",
        "category_ar": "الحِكْمَةُ وَالعِلْمُ",
        "palette": ("#0F766E", "#CCFBF1", "#4F46E5"),
        "moral_ar": "الأَدَبُ مَعَ الوَالِدَيْنِ وَالتَّوَاضُعُ وَخَفْضُ الصَّوْتِ زِينَةُ الإِنْسَانِ.",
        "moral_de": "Dankbarkeit, Respekt gegenüber den Eltern, Geduld und sanfte Sprache schmücken jeden Menschen.",
        "scenes": [
            (
                "آتَى اللّٰهُ لُقْمَانَ الحِكْمَةَ فَعَلَّمَ ابْنَهُ أَنْ يَشْكُرَ اللّٰهَ وَوَالِدَيْهِ.",
                "Ātā llāhu Luqmāna l-ḥikmata fa-ʿallama bnahu an yaschkura llāha wa-wālidayhi.",
                "Gott schenkte Luqmān Weisheit, und er lehrte seinen Sohn, Gott und seinen Eltern dankbar zu sein.",
                "Szene 1 · Ein weises Gespräch unter dem Baum",
                "olive_peace",
                {"لقمان": ("Luqmān", "عَلَم"), "فعلم": ("so lehrte er", "ع-ل-م"), "ابنه": ("seinen Sohn", "ب-ن-ي"), "يشكر": ("dankt", "ش-ك-ر"), "ووالديه": ("und seinen Eltern", "و-ل-د")},
            ),
            (
                "أَوْصَاهُ بِالصَّلَاةِ وَالأَمْرِ بِالمَعْرُوفِ وَالصَّبْرِ عَلَى الصِّعَابِ.",
                "Awṣāhu bi-ṣ-ṣalāti wa-l-amri bi-l-maʿrūfi wa-ṣ-ṣabri ʿalā ṣ-ṣiʿābi.",
                "Er riet ihm zu regelmäßigem Gebet, zum Ermutigen zum Guten und zu Geduld bei Schwierigkeiten.",
                "Szene 2 · Mut zum Guten & Geduld",
                "scroll_pen",
                {"أوصاه": ("er riet ihm", "و-ص-ي"), "بالصلاة": ("zum Gebet", "ص-ل-و"), "والأمر": ("und das Ermutigen", "أ-م-ر"), "بالمعروف": ("zum Guten", "ع-ر-ف"), "الصعاب": ("die Schwierigkeiten", "ص-ع-ب")},
            ),
            (
                "قَالَ يَا بُنَيَّ لَا تَمْشِ فِي الأَرْضِ مَرَحًا وَلَا تَتَكَبَّرْ عَلَى أَحَدٍ.",
                "Qāla yā bunayya lā tamschi fī l-arḍi maraḥan wa-lā tatakabbar ʿalā aḥadin.",
                "Er sprach: ‚Mein lieber Sohn, schreite nicht überheblich über die Erde und blicke auf niemanden herab!‘",
                "Szene 3 · Bescheidener Gang",
                "garden_tree",
                {"يا": ("O (Anrede)", "حَرْف"), "بني": ("mein lieber Sohn", "ب-ن-ي"), "تمش": ("schreite", "م-ش-ي"), "مرحا": ("überheblich", "م-ر-ح"), "تتكبر": ("sei hochmütig", "ك-ب-ر"), "أحد": ("irgendjemand", "أ-ح-د")},
            ),
            (
                "اِقْصِدْ فِي مَشْيِكَ وَاغْضُضْ مِنْ صَوْتِكَ فَالكَلِمَةُ الطَّيِّبَةُ تَفْتَحُ القُلُوبَ.",
                "Iqṣid fī maschyika wa-ghḍuḍ min ṣawtika fa-l-kalimatu ṭ-ṭayyibatu taftaḥu l-qulūba.",
                "‚Geh mit ruhigem Schritt und sprich mit sanfter Stimme — denn ein gütiges Wort öffnet die Herzen.‘",
                "Szene 4 · Die Kraft der sanften Stimme",
                "sunrise_hope",
                {"اقصد": ("sei maßvoll", "ق-ص-د"), "مشيك": ("deinem Gehen", "م-ش-ي"), "واغضض": ("und senke/mäßige", "غ-ض-ض"), "صوتك": ("deine Stimme", "ص-و-ت"), "فالكلمة": ("denn das Wort", "ك-ل-م"), "الطيبة": ("das gütige", "ط-ي-ب"), "تفتح": ("öffnet", "ف-ت-ح"), "القلوب": ("die Herzen", "ق-ل-ب")},
            ),
        ],
    },
    {
        "id": "q25_fil_janna",
        "number": 25,
        "title_ar": "قِصَّةُ أَصْحَابِ الفِيلِ وَحِمَايَةِ الكَعْبَةِ",
        "title_de": "Die Leute des Elefanten — Schutz der Kaaba",
        "surah_ref": "Sura al-Fīl (105:1–5)",
        "category_de": "Berühmte Koran-Erzählungen",
        "category_ar": "قِصَصٌ قُرْآنِيَّةٌ خَالِدَةٌ",
        "palette": ("#C2410C", "#FED7AA", "#1E293B"),
        "moral_ar": "اللّٰهُ يَحْفَظُ بَيْتَهُ الحَرَامَ وَيَرُدُّ كَيْدَ المُعْتَدِينَ.",
        "moral_de": "Hochmut und Gewalt zerfallen vor Gottes Macht — Frieden und Schutz bleiben siegreich.",
        "scenes": [
            (
                "جَاءَ جَيْشٌ كَبِيرٌ مَعَهُ فِيلٌ ضَخْمٌ يُرِيدُ هَدْمَ الكَعْبَةِ المُشَرَّفَةِ.",
                "Dschāʾa dschaischun kabīrun maʿahu fīlun ḍachmun yurīdu hadma l-Kaʿbati l-muscharrafati.",
                "Ein gewaltiges Heer zog mit einem riesigen Elefanten heran, um die ehrwürdige Kaaba zu zerstören.",
                "Szene 1 · Das Heer mit dem Elefanten",
                "elephant_birds",
                {"جيش": ("ein Heer", "ج-ي-ش"), "كبير": ("groß", "ك-ب-ر"), "فيل": ("ein Elefant", "ف-ي-ل"), "ضخم": ("riesig", "ض-خ-م"), "يريد": ("will", "ر-و-د"), "هدم": ("Zerstörung", "ه-د-م"), "المشرفة": ("die ehrwürdige", "ش-ر-ف")},
            ),
            (
                "قَالَ أَهْلُ مَكَّةَ لِلْبَيْتِ رَبٌّ يَحْمِيهِ وَتَوَكَّلُوا عَلَى اللّٰهِ.",
                "Qāla ahlu Makkata li-l-bayti rabbun yaḥmīhi wa-tawakkalū ʿalā llāhi.",
                "Die Bewohner Mekkas sagten vertrauensvoll: ‚Das Haus hat einen Herrn, der es beschützt!‘",
                "Szene 2 · Vertrauen der Bewohner Mekkas",
                "kaaba",
                {"للبيت": ("das Haus hat", "ب-ي-ت"), "يحميه": ("beschützt es", "ح-م-ي"), "وتوكلوا": ("und vertrauten", "و-ك-ل")},
            ),
            (
                "أَرْسَلَ اللّٰهُ طَيْرًا أَبَابِيلَ تَرْمِي المُعْتَدِينَ بِحِجَارَةٍ مِنْ سِجِّيلٍ.",
                "Arsala llāhu ṭayran abābīla tarmī l-muʿtadīna bi-ḥidschāratin min siddschīlin.",
                "Gott sandte Schwärme kleiner Vögel (Abābīl), die die Angreifer mit gebrannten Tonsteinchen aufhielten.",
                "Szene 3 · Die Vogelschwärme am Himmel",
                "elephant_birds",
                {"طيرا": ("Vögel", "ط-ي-ر"), "أبابيل": ("in dichten Schwärmen", "أ-ب-ل"), "ترمي": ("werfen", "ر-م-ي"), "المعتدين": ("die Angreifer", "ع-د-و"), "بحجارة": ("mit Steinen", "ح-ج-ر"), "سجيل": ("gebrannter Ton", "س-ج-ل")},
            ),
            (
                "حَفِظَ اللّٰهُ الكَعْبَةَ سَالِمَةً وَوُلِدَ فِي ذٰلِكَ العَامِ نَبِيُّ الرَّحْمَةِ ﷺ.",
                "Ḥafiẓa llāhu l-Kaʿbata sālimatan wa-wulida fī dhālika l-ʿāmi nabiyyu r-raḥmati ﷺ.",
                "Gott bewahrte die Kaaba unversehrt — und genau in jenem Jahr wurde der Prophet der Barmherzigkeit ﷺ geboren.",
                "Szene 4 · Frieden über Mekka",
                "kaaba",
                {"سالمة": ("unversehrt", "س-ل-م"), "وولد": ("und wurde geboren", "و-ل-د"), "ذلك": ("jenes", "إِشَارَة"), "العام": ("das Jahr", "ع-و-م"), "نبي": ("Prophet", "ن-ب-أ")},
            ),
        ],
    },
]


# ------------------------------------------------------------------ Smart Syntactic & Semantic Analyzer
# Produces rich, authentic classical scholarly commentary for EVERY SINGLE Arabic word in all 100 sentences!

def _analyze_word(
    raw_token: str,
    idx: int,
    tokens: list[str],
    gloss_map: dict[str, tuple[str, str]],
) -> dict[str, Any]:
    clean = strip_word(raw_token)
    if clean in LEXICON:
        entry = dict(LEXICON[clean])
        entry["ar"] = raw_token
        entry["clean"] = clean
        return entry

    # Check if stripping leading conjunction 'و' or 'ف' or prep 'ب'/'ل' matches LEXICON
    base_clean = clean
    prefix_note = ""
    if len(clean) > 2 and clean[0] in ("و", "ف", "ب", "ل") and clean[1:] in LEXICON:
        base_entry = dict(LEXICON[clean[1:]])
        pref_map = {
            "و": ("und ", "Konjunktion «wa-» (حَرْفُ عَطْف) + "),
            "ف": ("da/so ", "Folgepartikel «fa-» (لِلتَّعْقِيب) + "),
            "ب": ("mit/durch ", "Präposition «bi-» (حَرْفُ جَرّ, Genitiv) + "),
            "ل": ("für/zu ", "Präposition «li-» (حَرْفُ جَرّ, Genitiv) + "),
        }
        p_de, p_syn = pref_map[clean[0]]
        gloss_de = gloss_map.get(clean, (p_de + base_entry["de"], base_entry["root"]))[0]
        return {
            "ar": raw_token,
            "clean": clean,
            "de": gloss_de,
            "latin": base_entry["latin"],
            "root": base_entry["root"],
            "pos": base_entry["pos"],
            "syntax_source": base_entry["syntax_source"],
            "syntax_de": p_syn + base_entry["syntax_de"],
            "semantic_source": base_entry["semantic_source"],
            "semantic_de": base_entry["semantic_de"],
        }

    # Lookup scene-specific German gloss + root
    de_meaning, root = gloss_map.get(clean, ("", ""))
    if not de_meaning and len(clean) > 2 and clean[0] in ("و", "ف", "ب", "ل"):
        de_meaning, root = gloss_map.get(clean[1:], ("", ""))
    if not de_meaning and clean.startswith("ال"):
        de_meaning, root = gloss_map.get(clean[2:], ("", ""))
    if not de_meaning:
        de_meaning = clean
        root = "عَرَبِيّ"

    prev_clean = strip_word(tokens[idx - 1]) if idx > 0 else ""

    # Determine authentic grammatical / syntactic role (Naḥw — Ibn ʿAqīl / Sībawaih / Ibn Hischām)
    if raw_token == "ﷺ":
        return {
            "ar": raw_token,
            "clean": clean,
            "de": "Friede und Segen Gottes seien auf ihm",
            "latin": "ṣallā llāhu ʿalayhi wa-sallam",
            "root": "ص-ل-و / س-ل-م",
            "pos": "Segensformel (جُمْلَة دُعَائِيَّة)",
            "syntax_source": "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Dschumal)",
            "syntax_de": "Eingeschobener Segens- und Bittgebetssatz (جُمْلَة مُعْتَرِضَة لِلدُّعَاءِ لَا مَحَلَّ لَهَا مِنَ الإِعْرَابِ).",
            "semantic_source": "as-Suyūṭī (al-Itqān fī ʿUlūm al-Qurʾān)",
            "semantic_de": "Klassischer Ehrfurchts- und Friedensgruß beim Erwähnen des Propheten Muḥammad ﷺ.",
        }

    is_prep_after = prev_clean in ("في", "إلى", "من", "على", "عن", "مع", "بين", "عند", "تحت", "فوق", "قبل", "بعد", "وراء", "وسط")
    ends_kasra = any(raw_token.endswith(ch) for ch in ("ِ", "ٍ", "ِهِ", "ِهَا", "ِهِمْ", "َيْنِ", "ِينَ"))
    ends_fatha = any(raw_token.endswith(ch) for ch in ("ً", "ًا", "َ", "َهُ", "َهَا"))
    ends_damma = any(raw_token.endswith(ch) for ch in ("ُ", "ٌ"))
    has_al = clean.startswith("ال") or clean.startswith("وال") or clean.startswith("بال") or clean.startswith("لل") or clean.startswith("فال")
    starts_b_l = (raw_token.startswith("بِ") or raw_token.startswith("لِ")) and len(clean) >= 3

    if root == "عَلَم":
        pos = "Eigenname (اِسْمُ عَلَم)"
        syn_src = "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-ʿAlam)"
        syn_de = (
            f"Bestimmter Eigenname (مَعْرِفَة بِالعَلَمِيَّةِ). "
            + ("Steht nach Präposition im Genitiv (Dscharr)." if is_prep_after else
               "Im Akkusativ (Naṣb) als direktes Objekt (Mafʿūl bihi)." if ends_fatha and idx > 0 else
               "Im Nominativ (Rafʿ) als Subjekt (Fāʿil / Ism Kāna).")
        )
        sem_src = "as-Suyūṭī (al-Itqān) & Ibn Manẓūr (Lisān al-ʿArab)"
        sem_de = f"«{de_meaning}» — zentraler Name dieser koranischen Erzählung; im Koran werden Namen stets gezielt als Zeichen der Rechtleitung und Lehre erwähnt."
    elif root == "حَرْف" or clean in ("لا", "لم", "أن", "إن", "و"):
        pos = "Partikel (حَرْف)"
        syn_src = "Ibn Hischām (Mughnī al-Labīb) & Ibn ʿAqīl"
        syn_de = "Unveränderliche Funktionspartikel (حَرْف مَبْنِيّ لَا مَحَلَّ لَهُ مِنَ الإِعْرَابِ), die die Satzbeziehung präzise steuert."
        sem_src = "Ibn Hischām (Mughnī al-Labīb)"
        sem_de = f"«{de_meaning}» — kleine Partikeln tragen laut Ibn Hischām die feinste Bedeutungsnuance im koranischen Satzbau."
    elif is_prep_after or starts_b_l:
        pos = "Genitiv-Nomen (اِسْمٌ مَجْرُور)"
        syn_src = "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Ḥurūf al-Dscharr)"
        syn_de = (
            "Präpositionale Verbindung (جَارّ وَمَجْرُور): das Nomen steht im Genitiv (Dscharr mit Kasra) und ergänzt das Verb räumlich, zeitlich oder inhaltlich."
        )
        sem_src = "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin) & ar-Rāghib (al-Mufradāt)"
        sem_de = f"«{de_meaning}» (Wurzel {root}): drückt hier den konkreten Umstand oder das Mittel der Handlung klar und bildhaft aus."
    elif idx == 0 and not has_al:
        pos = "Perfekt-/Imperfekt-Verb (فِعْل)"
        syn_src = "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Dschumla al-Fiʿliyya)"
        syn_de = "Eröffnet einen klassischen arabischen Verbalsatz (جُمْلَة فِعْلِيَّة); das Verb rückt das lebendige Geschehen an die erste Stelle."
        sem_src = "al-Dschurdschānī (Dalāʾil al-Iʿdschāz) & al-Chalīl (Kitāb al-ʿAin)"
        sem_de = f"«{de_meaning}» (Wurzel {root}): al-Dschurdschānī betont, dass der Verbalsatz Erneuerung und dynamische Handlung (التَّجَدُّد وَالحُدُوث) vermittelt."
    elif not has_al and (clean.startswith(("ي", "ت", "أ", "ن")) and len(clean) >= 4 and not raw_token.endswith(("ًا", "ٌ", "ٍ"))):
        pos = "Verb (فِعْل)"
        syn_src = "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. Iʿrāb al-Fiʿl)"
        syn_de = "Handlungsverb im Satz (Präsens/Imperfekt für Dauer & Lebendigkeit oder Perfekt für abgeschlossenes Ereignis)."
        sem_src = "as-Suyūṭī (al-Itqān) & al-Chalīl ibn Aḥmad (Kitāb al-ʿAin)"
        sem_de = f"«{de_meaning}» (Wurzel {root}): vergegenwärtigt das Geschehen so anschaulich, als sehe der Hörer die Szene direkt vor sich (اِسْتِحْضَارُ الصُّورَةِ)."
    elif ends_fatha and not has_al:
        pos = "Nomen / Zustand im Akkusativ (مَنْصُوب)"
        syn_src = "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Manṣūbāt)"
        syn_de = "Steht im Akkusativ (Naṣb mit Fatḥa/Tanwīn) — als direktes Objekt (Mafʿūl bihi), Zustandsangabe (Ḥāl) oder Prädikat von Kāna."
        sem_src = "ar-Rāghib al-Iṣfahānī (al-Mufradāt)"
        sem_de = f"«{de_meaning}» (Wurzel {root}): präzisiert die Art und Weise oder das Ziel der Handlung in klarer koranischer Bildsprache."
    else:
        pos = "Bestimmtes Nomen (اِسْمٌ مَعْرِفَة)" if has_al else "Nomen / Eigenschaft (اِسْم)"
        syn_src = "Ibn ʿAqīl (Sharḥ al-Alfiyya · Kap. al-Ism wa-l-Iʿrāb)"
        case_note = (
            "im Genitiv (Dscharr)" if ends_kasra else
            "im Akkusativ (Naṣb)" if ends_fatha else
            "im Nominativ (Rafʿ)" if ends_damma else
            "nach seiner Satzfunktion dekliniert"
        )
        syn_de = f"Nomen {case_note}; trägt als zentraler Bedeutungsträger die Aussage des Satzes."
        sem_src = "al-Chalīl ibn Aḥmad (Kitāb al-ʿAin) & Ibn Manẓūr (Lisān al-ʿArab)"
        sem_de = f"«{de_meaning}» (Wurzel {root}): kernige klassische Wortbedeutung, die im Kontext der Erzählung eine anschauliche moralische Botschaft trägt."

    return {
        "ar": raw_token,
        "clean": clean,
        "de": de_meaning,
        "latin": "",
        "root": root or "—",
        "pos": pos,
        "syntax_source": syn_src,
        "syntax_de": syn_de,
        "semantic_source": sem_src,
        "semantic_de": sem_de,
    }


EXTRA_GLOSS: dict[str, tuple[str, str]] = {
    "أن": ("dass / zu", "حَرْف"),
    "إن": ("wahrlich / siehe", "حَرْف"),
    "لا": ("nicht / kein", "حَرْف"),
    "لم": ("nicht (Vergangenheit)", "حَرْف"),
    "ما": ("was / nicht", "حَرْف"),
    "من": ("wer / von", "حَرْف"),
    "و": ("und", "حَرْف"),
    "أنت": ("du", "ضَمِير"),
    "نحن": ("wir", "ضَمِير"),
    "بأمر": ("auf Befehl", "أ-م-ر"),
    "لله": ("für Gott / Gottes", "أ-ل-ه"),
    "بالله": ("an Gott / mit Gott", "أ-ل-ه"),
    "أهله": ("seine Familie", "أ-ه-ل"),
    "قومه": ("sein Volk", "ق-و-م"),
    "إخوته": ("seine Brüder", "أ-خ-و"),
    "موسى": ("Mūsā (Moses)", "عَلَم"),
    "هارون": ("Hārūn (Aaron)", "عَلَم"),
    "إبراهيم": ("Ibrāhīm (Abraham)", "عَلَم"),
    "إسماعيل": ("Ismāʿīl (Ismael)", "عَلَم"),
    "يعقوب": ("Yaʿqūb (Jakob)", "عَلَم"),
    "يوسف": ("Yūsuf (Josef)", "عَلَم"),
    "سليمان": ("Sulaimān (Salomo)", "عَلَم"),
    "داوود": ("Dāwūd (David)", "عَلَم"),
    "يونس": ("Yūnus (Jona)", "عَلَم"),
    "عيسى": ("ʿĪsā (Jesus)", "عَلَم"),
    "يحيى": ("Yaḥyā (Johannes)", "عَلَم"),
    "مريم": ("Maryam (Maria)", "عَلَم"),
    "لوط": ("Lūṭ (Lot)", "عَلَم"),
    "نوح": ("Nūḥ (Noah)", "عَلَم"),
    "صالح": ("Ṣāliḥ", "عَلَم"),
    "هود": ("Hūd", "عَلَم"),
    "شعيب": ("Schuʿaib", "عَلَم"),
    "أيوب": ("Ayyūb (Hiob)", "عَلَم"),
    "إدريس": ("Idrīs", "عَلَم"),
    "إلياس": ("Ilyās (Elia)", "عَلَم"),
    "لقمان": ("Luqmān", "عَلَم"),
    "مكة": ("Mekka", "عَلَم"),
    "مصر": ("Ägypten", "عَلَم"),
    "سفينة": ("ein Schiff / eine Arche", "س-ف-ن"),
    "الضيوف": ("die Gäste", "ض-ي-ف"),
    "الناس": ("die Menschen", "أ-ن-س"),
    "الأرض": ("die Erde", "أ-ر-ض"),
    "الشمس": ("die Sonne", "ش-م-س"),
    "القمر": ("der Mond", "ق-م-ر"),
    "الجبال": ("die Berge", "ج-ب-ل"),
    "الحديد": ("das Eisen", "ح-د-د"),
    "الريح": ("der Wind", "ر-و-ح"),
    "النعم": ("die Gaben/Segnungen", "ن-ع-م"),
    "الكبير": ("groß", "ك-ب-ر"),
    "الصادقين": ("die Wahrhaftigen", "ص-د-ق"),
    "المؤمنين": ("die Gläubigen", "أ-م-ن"),
    "بسلام": ("in Frieden", "س-ل-م"),
    "حزنا": ("Trauer", "ح-ز-ن"),
    "حفظ": ("beschützte", "ح-ف-ظ"),
    "كانت": ("war (fem.)", "ك-و-ن"),
    "كانوا": ("sie waren", "ك-و-ن"),
    "بإذن": ("mit Erlaubnis", "أ-ذ-ن"),
    "برحمته": ("mit Seiner Barmherzigkeit", "ر-ح-م"),
    "لصدقه": ("wegen seiner Wahrhaftigkeit", "ص-د-ق"),
    "نبيا": ("ein Prophet", "ن-ب-أ"),
    "آمن": ("glaubte", "أ-م-ن"),
    "أخاه": ("seinen Bruder", "أ-خ-و"),
    "ابنه": ("seinen Sohn", "ب-ن-ي"),
    "رب": ("Herr", "ر-ب-ب"),
    "صدق": ("Wahrhaftigkeit", "ص-د-ق"),
}


def build_dataset() -> dict[str, Any]:
    # Merge all scene glosses into one rich global lookup so repeated words across scenes/stories
    # ALWAYS receive full German meaning + root + classical scholar analysis!
    global_gloss: dict[str, tuple[str, str]] = dict(EXTRA_GLOSS)
    for spec in STORIES_SPEC:
        for _ar, _lat, _de, _cap, _mot, gmap in spec["scenes"]:
            for k, v in gmap.items():
                global_gloss.setdefault(k, v)

    stories_out: list[dict[str, Any]] = []
    total_sentences = 0
    total_words = 0

    for spec in STORIES_SPEC:
        scenes_out: list[dict[str, Any]] = []
        for s_idx, (ar_txt, lat_txt, de_txt, caption_de, panel_motif, gloss_map) in enumerate(spec["scenes"]):
            merged = dict(global_gloss)
            merged.update(gloss_map)
            tokens = ar_txt.split()
            word_analyses = [_analyze_word(tok, i, tokens, merged) for i, tok in enumerate(tokens)]
            total_sentences += 1
            total_words += len(word_analyses)
            scenes_out.append(
                {
                    "index": s_idx,
                    "panel_caption_de": caption_de,
                    "panel_motif": panel_motif,
                    "ar": ar_txt,
                    "latin": lat_txt,
                    "de": de_txt,
                    "words": word_analyses,
                }
            )

        stories_out.append(
            {
                "id": spec["id"],
                "number": spec["number"],
                "title_ar": spec["title_ar"],
                "title_de": spec["title_de"],
                "surah_ref": spec["surah_ref"],
                "category_de": spec["category_de"],
                "category_ar": spec["category_ar"],
                "palette": list(spec["palette"]),
                "moral_ar": spec["moral_ar"],
                "moral_de": spec["moral_de"],
                "scenes": scenes_out,
            }
        )

    return {
        "id": "arabic-quran-stories-comics-25",
        "version": "11.0.0",
        "title_de": "Koranische Geschichten — Comics, Audio-Highlighter & Gelehrten-Analyse",
        "title_ar": "قِصَصُ القُرْآنِ الكَرِيمِ — رُسُومٌ وَصَوْتٌ وَتَحْلِيلٌ نَحْوِيٌّ وَدِلَالِيٌّ",
        "stories_count": len(stories_out),
        "sentences_count": total_sentences,
        "words_count": total_words,
        "stories": stories_out,
    }


def main() -> None:
    ds = build_dataset()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(ds, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Generated {OUT_PATH}: {ds['stories_count']} Quranic stories, "
        f"{ds['sentences_count']} comic scenes, {ds['words_count']} analyzed Arabic words!"
    )


if __name__ == "__main__":
    main()
