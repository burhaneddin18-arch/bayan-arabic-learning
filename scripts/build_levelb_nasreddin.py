#!/usr/bin/env python3
"""
Builds 30 authentic, humorous, fully vocalized (Tashkeel/Harakat) Mullah Nasreddin
(جُحَا / مُلَّا نَصْرُ الدِّينِ) anecdotes for Bayan Level B (Stufe B · Grammatik & Textverständnis),
organized into 6 progressive grammar units (5 anecdotes each = 30 anecdotes).

Every anecdote includes:
- 4-5 vocalized Arabic sentences + transliteration + German translation
- Nasreddin's witty moral/punchline
- Slow, clear B-level grammar lesson + 4 clickable audio examples
- 3 targeted interactive grammar exercises with instant explanations
- 2 cloze (Lückentext) exercises + 2 comprehension checks for 100% mastery
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "app" / "data" / "arabic_levelb_nasreddin.json"

UNITS = [
    {
        "id": "unit1_nominal",
        "number": 1,
        "name_de": "Lektion 1 · Nominalsatz & Adjektive",
        "name_ar": "الدَّرْسُ ١ · الجُمْلَةُ الاسْمِيَّةُ وَالصِّفَة",
        "level": "A2+",
        "grammar": {
            "topic_de": "Der arabische Nominalsatz (kein „ist“!) & Adjektiv-Angleichung",
            "topic_ar": "الجُمْلَةُ الاسْمِيَّةُ وَمُطَابَقَةُ الصِّفَةِ لِلْمَوْصُوفِ",
            "explanation_de": (
                "Im Arabischen braucht der Nominalsatz in der Gegenwart kein Verb „sein“. "
                "Man stellt einfach das bestimmte Subjekt (المُبْتَدَأ mit الـ) vor das unbestimmte Prädikat (الخَبَر ohne الـ): "
                "«الحِمَارُ كَسُولٌ» = Der Esel (ist) faul.\n"
                "Ein Adjektiv (الصِّفَة) steht IMMER HINTER dem Nomen und passt sich in Geschlecht (ـة) und Bestimmtheit (الـ) an: "
                "«البَيْتُ الكَبِيرُ» (das große Haus), «القِصَّةُ الجَمِيلَةُ» (die schöne Geschichte)."
            ),
            "explanation_ar": (
                "تَتَكَوَّنُ الجُمْلَةُ الاسْمِيَّةُ مِنْ مُبْتَدَأٍ مَعْرِفَةٍ وَخَبَرٍ نَكِرَةٍ، مِثْلَ: «الحِمَارُ كَسُولٌ». "
                "أَمَّا الصِّفَةُ فَتَأْتِي دَائِمًا بَعْدَ المَوْصُوفِ وَتُطَابِقُهُ فِي التَّعْرِيفِ وَالتَّذْكِيرِ وَالتَّأْنِيثِ."
            ),
            "rule_de": "Merkregel: الـ + Nomen + unbestimmtes Adjektiv = ganzer Satz („ist“). الـ + Nomen + الـ + Adjektiv = Wortgruppe („der große …“).",
            "rule_ar": "قَاعِدَة: «البَيْتُ كَبِيرٌ» (جملة تامّة) ← أَمَّا «البَيْتُ الكَبِيرُ» (موصوف وصفة).",
            "examples": [
                ("الحِمَارُ كَسُولٌ.", "al-ḥimāru kasūlun.", "Der Esel ist faul.", "Nominalsatz (Subjekt mit الـ + Prädikat ohne الـ)"),
                ("المِصْبَاحُ مُضِيءٌ جِدًّا.", "al-miṣbāḥu muḍīʾun dschiddan.", "Die Laterne ist sehr hell.", "Kein Verb 'ist' nötig"),
                ("البَيْتُ الفَارِغُ هَادِئٌ.", "al-baytu l-fārighu hādiʾun.", "Das leere Haus ist ruhig.", "Adjektiv الفَارِغُ passt sich mit الـ an"),
                ("هَذِهِ حِكَايَةٌ طَرِيفَةٌ.", "hādhihi ḥikāyatun ṭarīfatun.", "Das ist eine lustige Geschichte.", "Weibliche Endung ـة bei Nomen & Adjektiv"),
            ],
        },
    },
    {
        "id": "unit2_past",
        "number": 2,
        "name_de": "Lektion 2 · Verbalsatz & Vergangenheit",
        "name_ar": "الدَّرْسُ ٢ · الجُمْلَةُ الفِعْلِيَّةُ وَالمَاضِي",
        "level": "A2+",
        "grammar": {
            "topic_de": "Verb-Subjekt-Objekt (VSO) & Vergangenheits-Endungen (المَاضِي)",
            "topic_ar": "تَرْتِيبُ الجُمْلَةِ الفِعْلِيَّةِ وَتَصْرِيفُ الفِعْلِ المَاضِي",
            "explanation_de": (
                "In arabischen Geschichten steht das Verb meistens GANZ AM ANFANG des Satzes (Verb → Subjekt → Objekt): "
                "«ذَهَبَ جُحَا إِلَى السُّوقِ» (Ging Nasreddin zum Markt).\n"
                "Die Vergangenheit (المَاضِي) erkennt man an den Endungen: "
                "er: كَتَبَ (Grundform), sie: كَتَبَتْ (ـتْ), ich: كَتَبْتُ (ـتُ), du (m.): كَتَبْتَ (ـتَ), wir: كَتَبْنَا (ـنَا), sie (Pl.): كَتَبُوا (ـوا)."
            ),
            "explanation_ar": (
                "تَبْدَأُ الجُمْلَةُ الفِعْلِيَّةُ بِالفِعْلِ ثُمَّ الفَاعِلِ ثُمَّ المَفْعُولِ بِهِ. "
                "فِي المَاضِي نُضِيفُ ضَمَائِرَ فِي النِّهَايَةِ: ذَهَبَ (هو)، ذَهَبَتْ (هي)، ذَهَبْتُ (أنا)، ذَهَبْنَا (نحن)، ذَهَبُوا (هم)."
            ),
            "rule_de": "Merkregel Vergangenheit: Endung entscheidet! ـتُ = ich, ـتْ = sie, ـنَا = wir, ـوا = sie (Plural).",
            "rule_ar": "قَاعِدَة المَاضِي: ـتُ (أنا) · ـتَ (أنتَ) · ـتْ (هي) · ـنَا (نحن) · ـوا (هم).",
            "examples": [
                ("اسْتَعَارَ جُحَا قِدْرًا كَبِيرَةً.", "istaʿāra dschuḥā qidran kabīratan.", "Nasreddin lieh sich einen großen Topf.", "Verb (اسْتَعَارَ) steht am Satzanfang"),
                ("وَلَدَتِ القِدْرُ قِدْرًا صَغِيرَةً!", "waladati l-qidru qidran ṣaghīratan!", "Der Topf hat ein kleines Töpfchen geboren!", "Weibliche Endung ـتْ für قِدْر"),
                ("بِعْتُ البَيْتَ لَكِنَّ المِسْمَارَ لِي.", "biʿtu l-bayta lākinna l-mismāra lī.", "Ich habe das Haus verkauft, aber der Nagel gehört mir.", "ـتُ = 1. Person Singular (ich)"),
                ("ضَحِكَ النَّاسُ كَثِيرًا.", "ḍaḥika n-nāsu kathīran.", "Die Leute lachten sehr.", "Steht das Verb VOR dem Plural-Subjekt, bleibt es im Singular!"),
            ],
        },
    },
    {
        "id": "unit3_present_neg",
        "number": 3,
        "name_de": "Lektion 3 · Gegenwart, Zukunft & Verneinung",
        "name_ar": "الدَّرْسُ ٣ · المُضَارِعُ وَالمُسْتَقْبَلُ وَالنَّفْي",
        "level": "B1-",
        "grammar": {
            "topic_de": "Gegenwart (أَ/تَ/يَ/نَ), Zukunft (سَـ) & die 4 wichtigsten Verneinungen",
            "topic_ar": "أَحْرُفُ المُضَارَعَةِ وَالمُسْتَقْبَلُ وَأَدَوَاتُ النَّفْيِ",
            "explanation_de": (
                "Die Gegenwart (المُضَارِع) beginnt mit einem der 4 Präfixe أَنَيْتُ: أَ (ich: أَقْرَأُ), تَ (du/sie: تَقْرَأُ), يَ (er: يَقْرَأُ), نَ (wir: نَقْرَأُ). "
                "Für die Zukunft setzt man einfach «سَـ» davor: «سَيَقْرَأُ» (er wird lesen)!\n"
                "Verneinung je nach Zeitform: «لَا» verneint die Gegenwart (لَا أَعْرِفُ = ich weiß nicht), "
                "«لَمْ» verneint die Vergangenheit (لَمْ يَأْكُلْ = er hat nicht gegessen), "
                "«لَنْ» verneint die Zukunft (لَنْ يَسْقُطَ = er wird nicht fallen), "
                "«لَيْسَ» verneint Nominalsätze (لَيْسَ هُنَا = ist nicht hier)."
            ),
            "explanation_ar": (
                "يَبْدَأُ الفِعْلُ المُضَارِعُ بِأَحَدِ أَحْرُفِ (أ، ن، ي، ت)، وَلِلْمُسْتَقْبَلِ نُضِيفُ (سَـ) أَوْ (سَوْفَ). "
                "أَدَوَاتُ النَّفْيِ: لَا (لِلْحَاضِرِ)، لَمْ (لِلْمَاضِي)، لَنْ (لِلْمُسْتَقْبَلِ)، لَيْسَ (لِلْجُمْلَةِ الاسْمِيَّةِ)."
            ),
            "rule_de": "Merkregel Verneinung: لَا = jetzt nicht · لَمْ = damals nicht · لَنْ = künftig nicht · لَيْسَ = kein / ist nicht.",
            "rule_ar": "قَاعِدَة النَّفْي: لَا (حاضر) · لَمْ (ماضٍ) · لَنْ (مستقبل) · لَيْسَ (جملة اسمية).",
            "examples": [
                ("أَنَا أَقْرَأُ الكِتَابَ الآنَ.", "anā aqraʾu l-kitāba l-āna.", "Ich lese jetzt das Buch.", "Präfix أَ = ich (Gegenwart)"),
                ("سَيَتَعَلَّمُ الحِمَارُ القِرَاءَةَ!", "sayataʿallamu l-ḥimāru l-qirāʾata!", "Der Esel wird lesen lernen!", "سَـ + Gegenwart = Zukunft"),
                ("لَمْ آكُلْ مِنَ اللَّحْمِ شَيْئًا.", "lam ākul mina l-laḥmi schayʾan.", "Ich habe nichts vom Fleisch gegessen.", "لَمْ + Verb = verneinte Vergangenheit"),
                ("لَا تَقْطَعِ الغُصْنَ الَّذِي تَجْلِسُ عَلَيْهِ!", "lā taqṭaʿi l-ghuṣna lladhī tadschlisu ʿalayhi!", "Säge nicht den Ast ab, auf dem du sitzt!", "لَا + تَـ = Verbot (nicht tun!)"),
            ],
        },
    },
    {
        "id": "unit4_prep_idafa",
        "number": 4,
        "name_de": "Lektion 4 · Präpositionen, Possessiv & Idafa",
        "name_ar": "الدَّرْسُ ٤ · حُرُوفُ الجَرِّ وَالضَّمَائِرُ وَالإِضَافَة",
        "level": "B1-",
        "grammar": {
            "topic_de": "Präpositionen, Besitzendungen (ـي / ـكَ / ـهُ) & Genitivverbindung (الإِضَافَة)",
            "topic_ar": "حُرُوفُ الجَرِّ وَضَمَائِرُ المِلْكِيَّةِ وَتَرْكِيبُ الإِضَافَةِ",
            "explanation_de": (
                "Nach Präpositionen (فِي in, عَلَى auf, مِنْ aus/von, إِلَى zu, بِـ mit, لِـ für) erhält das Nomen ein Kasra (ـِ): «فِي البَيْتِ».\n"
                "Besitz („mein, dein, sein, ihr, unser“) wird direkt ans Wortende gehängt: مِعْطَفِي (mein Mantel), مِعْطَفُكَ (dein Mantel), مِعْطَفُهُ (sein Mantel).\n"
                "Bei der Genitivverbindung (الإِضَافَة) stehen zwei Nomen direkt zusammen — das erste hat NIE الـ: «مِعْطَفُ جُحَا» (Nasreddins Mantel), «بَابُ البَيْتِ» (die Tür des Hauses)."
            ),
            "explanation_ar": (
                "بَعْدَ حُرُوفِ الجَرِّ (فِي، عَلَى، مِنْ، إِلَى، بِـ، لِـ) يَكُونُ الاسْمُ مَجْرُورًا بِالكَسْرَةِ. "
                "وَتُضَافُ ضَمَائِرُ المِلْكِيَّةِ فِي آخِرِ الاسْمِ: كِتَابِي، كِتَابُكَ، كِتَابُهُ، كِتَابُهَا. "
                "وَفِي الإِضَافَةِ لَا يَأْخُذُ المُضَافُ (الـ)، مِثْلَ: «بَابُ البَيْتِ»."
            ),
            "rule_de": "Merkregel Idafa: Nomen 1 (ohne الـ) + Nomen 2 (mit الـ und Kasra ـِ) = „das … des …“ (z. B. حَبْلُ الجَارِ = das Seil des Nachbarn).",
            "rule_ar": "قَاعِدَة الإِضَافَة: اسْمٌ بِلَا (الـ) + اسْمٌ مَعْرِفَةٌ مَجْرُورٌ = «حَبْلُ الجَارِ».",
            "examples": [
                ("كُلْ يَا مِعْطَفِي الجَمِيلَ!", "kul yā miʿṭafī l-dschamīla!", "Iss, mein schöner Mantel!", "ـي am Ende = mein"),
                ("نَظَرَ جُحَا إِلَى حَمِيرِهِ العَشَرَةِ.", "naẓara dschuḥā ilā ḥamīrihi l-ʿascharati.", "Nasreddin schaute auf seine zehn Esel.", "إِلَى (Präposition) + ـهِ (seine)"),
                ("هَذَا حَبْلُ الجَارِ.", "hādhā ḥablu l-dschāri.", "Das ist das Seil des Nachbarn.", "Idafa: حَبْلُ (ohne الـ) + الجَارِ (mit Kasra)"),
                ("كَتَبَ الرِّسَالَةَ بِالقَلَمِ.", "kataba r-risālata bi-l-qalami.", "Er schrieb den Brief mit dem Stift.", "بِـ + الـ = mit dem (Kasra ـِ)"),
            ],
        },
    },
    {
        "id": "unit5_plural_q",
        "number": 5,
        "name_de": "Lektion 5 · Dual, Plural & Fragewörter",
        "name_ar": "الدَّرْسُ ٥ · المُثَنَّى وَالجَمْعُ وَأَدَوَاتُ الِاسْتِفْهَام",
        "level": "B1",
        "grammar": {
            "topic_de": "Die Zweizahl (Dual ـانِ), Pluralformen & präzise Fragewörter",
            "topic_ar": "المُثَنَّى وَالجَمْعُ السَّالِمُ وَالتَّكْسِيرُ وَأَدَوَاتُ السُّؤَالِ",
            "explanation_de": (
                "Das Arabische hat eine eigene Form für genau ZWEI Dinge — den Dual (المُثَنَّى) mit der Endung «ـانِ» (oder «ـيْنِ»): "
                "دَجَاجَةٌ (1 Huhn) → دَجَاجَتَانِ (2 Hühner), كِتَابٌ → كِتَابَانِ (2 Bücher)!\n"
                "Ab drei nutzt man den Plural: regelmäßig (مُعَلِّمُونَ / طَالِبَاتٌ) oder gebrochen (نَجْمَة → نُجُوم, سُؤَال → أَسْئِلَة).\n"
                "Wichtige Fragewörter: مَنْ (wer), مَاذَا (was), أَيْنَ (wo), كَمْ (wie viele — danach Singular im Akkusativ!), لِمَاذَا (warum), كَيْفَ (wie)."
            ),
            "explanation_ar": (
                "لِلدَّلَالَةِ عَلَى اثْنَيْنِ نَسْتَخْدِمُ المُثَنَّى بِإِضَافَةِ (ـانِ) أَوْ (ـيْنِ)، مِثْلَ: دَجَاجَتَانِ. "
                "أَمَّا بَعْدَ (كَمْ) الاسْتِفْهَامِيَّةِ فَيَأْتِي الاسْمُ مُفْرَدًا مَنْصُوبًا: «كَمْ نَجْمَةً فِي السَّمَاءِ؟»."
            ),
            "rule_de": "Merkregel: 2 Stück = einfach «ـانِ» anhängen! Nach «كَمْ» (wie viele?) steht im Arabischen der Singular mit ـًا (كَمْ نَجْمَةً).",
            "rule_ar": "قَاعِدَة: المُثَنَّى = مُفْرَد + (ـانِ) · بَعْدَ «كَمْ» يَأْتِي مُفْرَدٌ مَنْصُوبٌ (كَمْ كِتَابًا؟).",
            "examples": [
                ("عِنْدِي دَجَاجَتَانِ وَدِيكٌ وَاحِدٌ.", "ʿindī dschadschādschatāni wa-dīkun wāḥidun.", "Ich habe zwei Hühner und einen Hahn.", "Dual ـانِ bei دَجَاجَتَانِ"),
                ("كَمْ نَجْمَةً فِي السَّمَاءِ؟", "kam nadschmatan fī s-samāʾi?", "Wie viele Sterne sind am Himmel?", "كَمْ + Singular Akkusativ (نَجْمَةً)"),
                ("أَيْنَ مَرْكَزُ الأَرْضِ بِالضَّبْطِ؟", "ayna markazu l-arḍi bi-ḍ-ḍabṭi?", "Wo genau ist die Mitte der Erde?", "أَيْنَ = wo?"),
                ("طَرَحَ العُلَمَاءُ ثَلَاثَةَ أَسْئِلَةٍ.", "ṭaraḥa l-ʿulamāʾu thalāthata asʾilatin.", "Die Gelehrten stellten drei Fragen.", "Gebrochener Plural: عَالِم → عُلَمَاء، سُؤَال → أَسْئِلَة"),
            ],
        },
    },
    {
        "id": "unit6_clauses_comp",
        "number": 6,
        "name_de": "Lektion 6 · Nebensätze, Bedingung & Vergleiche",
        "name_ar": "الدَّرْسُ ٦ · الجُمَلُ المُرَكَّبَةُ وَالشَّرْطُ وَالتَّفْضِيل",
        "level": "B1",
        "grammar": {
            "topic_de": "Sätze verbinden (لِأَنَّ، عِنْدَمَا، إِذَا، لَكِنَّ) & Komparativ (أَفْعَلُ مِنْ)",
            "topic_ar": "أَدَوَاتُ الرَّبْطِ وَالشَّرْطِ وَاسْمُ التَّفْضِيلِ",
            "explanation_de": (
                "Auf Stufe B verbindest du zwei Gedanken zu flüssigen Sätzen:\n"
                "• «لِأَنَّ» (weil): «القَمَرُ أَنْفَعُ لِأَنَّهُ يُضِيءُ فِي اللَّيْلِ»\n"
                "• «عِنْدَمَا» (als / wenn): «عِنْدَمَا سَقَطَتِ الجَوْزَةُ...»\n"
                "• «إِذَا» (falls / wenn): «إِذَا رَكِبَ الاثْنَانِ تَعِبَ الحِمَارُ»\n"
                "• «لَكِنَّ» (aber) & Komparativ nach dem Muster «أَفْعَلُ مِنْ»: كَبِير → أَكْبَرُ مِنْ (größer als), نَافِع → أَنْفَعُ مِنْ (nützlicher als)!"
            ),
            "explanation_ar": (
                "نَرْبِطُ الجُمَلَ بِأَدَوَاتٍ مِثْلَ: لِأَنَّ (لِلسَّبَبِ)، عِنْدَمَا (لِلزَّمَانِ)، إِذَا (لِلشَّرْطِ)، لَكِنَّ (لِلِاسْتِدْرَاكِ). "
                "وَلِلْمُقَارَنَةِ نَسْتَخْدِمُ وَزْنَ «أَفْعَلَ مِنْ»: القَمَرُ أَنْفَعُ مِنَ الشَّمْسِ."
            ),
            "rule_de": "Merkregel Komparativ: Muster «أَفْعَلُ مِنْ» (z. B. أَكْبَرُ مِنْ = größer als) — unveränderlich für Maskulin & Feminin!",
            "rule_ar": "قَاعِدَة التَّفْضِيل: «أَفْعَلُ مِنْ» يَبْقَى بِصِيغَةٍ وَاحِدَةٍ لِلْمُذَكَّرِ وَالمُؤَنَّثِ.",
            "examples": [
                ("القَمَرُ أَنْفَعُ مِنَ الشَّمْسِ!", "al-qamaru anfaʿu mina sch-schamsi!", "Der Mond ist nützlicher als die Sonne!", "Komparativ أَنْفَعُ مِنْ"),
                ("لِأَنَّ الشَّمْسَ تَطْلُعُ فِي النَّهَارِ.", "li-anna sch-schamsa taṭluʿu fī n-nahāri.", "Weil die Sonne am Tag aufgeht.", "لِأَنَّ = weil (danach Akkusativ)"),
                ("عِنْدَمَا سَقَطَتِ الجَوْزَةُ شَكَرَ اللَّهَ.", "ʿindamā saqaṭati l-dschauzatu schakara llāha.", "Als die Walnuss herabfiel, dankte er Gott.", "عِنْدَمَا = als / wenn"),
                ("إِذَا اسْتَمَعْتَ لِلْجَمِيعِ لَنْ تَرْتَاحَ.", "idhā stamaʿta li-l-dschamīʿi lan tartāḥa.", "Wenn du auf alle hörst, wirst du keine Ruhe finden.", "إِذَا = Bedingungssatz (wenn/falls)"),
            ],
        },
    },
]

# 30 Classic Mullah Nasreddin (جُحَا) Anecdotes — 5 per Grammar Unit
# Format per anecdote:
# (title_ar, title_de, scene,
#  sentences: [(ar, latin, de, grammar_tag), ...],
#  moral: (ar, latin, de),
#  cloze_targets: [word1, word2],
#  grammar_exercises: [(prompt_de, prompt_ar, sentence_ar, options, correct_idx, exp_de, exp_ar), ...],
#  comprehension: [(q_de, q_ar, opts_de, opts_ar, correct_idx), (q2...)])

RAW_ANECDOTES: dict[str, list[tuple]] = {
    "unit1_nominal": [
        (
            "مِفْتَاحُ جُحَا تَحْتَ المِصْبَاحِ",
            "Der Schlüssel unter der Straßenlaterne",
            "lantern",
            [
                ("فِي اللَّيْلِ، الشَّارِعُ مُظْلِمٌ جِدًّا وَالمِصْبَاحُ الوَحِيدُ مُضِيءٌ.", "fī l-layli, sch-schāriʿu muẓlimun dschiddan wa-l-miṣbāḥu l-waḥīdu muḍīʾun.", "In der Nacht ist die Straße sehr dunkel und die einzige Laterne ist hell.", "Nominalsatz + Adjektiv"),
                ("جُحَا وَاقِفٌ تَحْتَ المِصْبَاحِ يَبْحَثُ عَنْ مِفْتَاحِهِ الصَّغِيرِ.", "dschuḥā wāqifun taḥta l-miṣbāḥi yabḥathu ʿan miftāḥihi ṣ-ṣaghīri.", "Nasreddin steht unter der Laterne und sucht seinen kleinen Schlüssel.", "Adjektiv-Angleichung (الصَّغِيرِ)"),
                ("سَأَلَهُ الجَارُ: أَيْنَ سَقَطَ المِفْتَاحُ يَا جُحَا؟", "saʾalahu l-dschāru: ayna saqaṭa l-miftāḥu yā dschuḥā?", "Der Nachbar fragte ihn: Wo ist der Schlüssel hingefallen, Nasreddin?", "Fragesatz"),
                ("قَالَ جُحَا: المِفْتَاحُ دَاخِلَ البَيْتِ، لَكِنَّ النُّورَ هُنَا أَوْضَحُ!", "qāla dschuḥā: al-miftāḥu dākhila l-bayti, lākinna n-nūra hunā auḍaḥu!", "Nasreddin sagte: Der Schlüssel ist drinnen im Haus, aber das Licht hier ist klarer!", "Nominalsatz"),
            ],
            ("البَحْثُ فِي المَكَانِ السَّهْلِ لَا يَحُلُّ المُشْكِلَةَ.", "al-baḥthu fī l-makāni s-sahli lā yaḥullu l-muschkilata.", "Dort zu suchen, wo es bequem ist, löst das Problem nicht."),
            ["المِصْبَاحِ", "البَيْتِ"],
            [
                ("Ergänze den Nominalsatz: „Die Straße ist dunkel“", "أَكْمِلِ الجُمْلَةَ الاسْمِيَّةَ:", "الشَّارِعُ ______.", ["مُظْلِمٌ", "المُظْلِمُ", "مُظْلِمَةٌ"], 0, "Im Nominalsatz ist das Prädikat unbestimmt (ohne الـ) und männlich wie الشَّارِعُ.", "الخَبَرُ يَكُونُ نَكِرَةً وَمُذَكَّرًا مِثْلَ المُبْتَدَأِ."),
                ("Wähle das passende Adjektiv zu «المِفْتَاحُ» (der kleine Schlüssel):", "اخْتَرِ الصِّفَةَ الصَّحِيحَةَ:", "المِفْتَاحُ ______", ["صَغِيرٌ", "الصَّغِيرُ", "الصَّغِيرَةُ"], 1, "Als Wortgruppe „der kleine Schlüssel“ bekommen beide الـ und sind maskulin.", "الصِّفَةُ تُطَابِقُ المَوْصُوفَ فِي التَّعْرِيفِ وَالتَّذْكِيرِ."),
                ("Welcher Satz bedeutet „Die Laterne ist hell“?", "أَيُّ جُمْلَةٍ تَعْنِي «المصباح مضيء»؟", "اخْتَرِ الجُمْلَةَ التَّامَّةَ:", ["المِصْبَاحُ مُضِيءٌ", "المِصْبَاحُ المُضِيءُ", "مِصْبَاحٌ المُضِيءُ"], 0, "Subjekt mit الـ + Prädikat ohne الـ ergibt den vollständigen Satz „ist hell“.", "المُبْتَدَأُ مَعْرِفَةٌ وَالخَبَرُ نَكِرَةٌ."),
            ],
            [
                ("Wo ist der Schlüssel tatsächlich hingefallen?", "أَيْنَ سَقَطَ المِفْتَاحُ حَقًّا؟", ["Drinnen im Haus", "Unter der Laterne", "Auf dem Markt"], ["دَاخِلَ البَيْتِ", "تَحْتَ المِصْبَاحِ", "فِي السُّوقِ"], 0),
                ("Warum sucht Nasreddin draußen unter der Laterne?", "لِمَاذَا يَبْحَثُ جُحَا تَحْتَ المِصْبَاحِ؟", ["Weil dort das Licht klarer ist", "Weil er den Nachbarn sucht", "Weil die Tür kaputt ist"], ["لِأَنَّ النُّورَ هُنَاكَ أَوْضَحُ", "لِأَنَّهُ يَبْحَثُ عَنِ الجَارِ", "لِأَنَّ البَابَ مَكْسُورٌ"], 0),
            ],
        ),
        (
            "القَمَرُ فِي البِئْرِ",
            "Wie Nasreddin den Mond aus dem Brunnen rettete",
            "moon_well",
            [
                ("اللَّيْلَةُ صَافِيَةٌ وَالقَمَرُ الكَامِلُ جَمِيلٌ فِي السَّمَاءِ.", "al-laylatu ṣāfiyatun wa-l-qamaru l-kāmilu dschamīlun fī s-samāʾi.", "Die Nacht ist klar und der Vollmond ist schön am Himmel.", "Weiblicher & männlicher Nominalsatz"),
                ("نَظَرَ جُحَا فِي البِئْرِ العَمِيقَةِ فَرَأَى صُورَةَ القَمَرِ فِي المَاءِ.", "naẓara dschuḥā fī l-biʾri l-ʿamīqati fa-raʾā ṣūrata l-qamari fī l-māʾi.", "Nasreddin schaute in den tiefen Brunnen und sah das Spiegelbild des Mondes im Wasser.", "Adjektiv العَمِيقَةِ"),
                ("قَالَ جُحَا: يَا إِلَهِي! القَمَرُ سَاقِطٌ فِي البِئْرِ، سَأُنْقِذُهُ بِالحَبْلِ!", "qāla dschuḥā: yā ilāhī! al-qamaru sāqiṭun fī l-biʾri, sa-unqidhuhu bi-l-ḥabli!", "Nasreddin rief: Oh je! Der Mond ist in den Brunnen gefallen, ich rette ihn mit dem Seil!", "Nominalsatz"),
                ("شَدَّ الحَبْلَ فَسَقَطَ عَلَى ظَهْرِهِ، فَرَأَى القَمَرَ فِي السَّمَاءِ وَقَالَ: الحَمْدُ لِلَّهِ، أَنْقَذْتُهُ!", "schadda l-ḥabla fa-saqaṭa ʿalā ẓahrihi, fa-raʾā l-qamara fī s-samāʾi wa-qāla: al-ḥamdu li-llāhi, anqadhtuhu!", "Er zog am Seil, fiel auf den Rücken, sah den Mond oben am Himmel und rief: Gott sei Dank, ich habe ihn gerettet!", "Pointe!"),
            ],
            ("قَبْلَ التَّصَرُّفِ السَّرِيعِ انْظُرْ إِلَى الأَعْلَى وَتَأَكَّدْ مِنَ الحَقِيقَةِ.", "qabla t-taṣarrufi s-sarīʿi unẓur ilā l-aʿlā wa-taʾakkad mina l-ḥaqīqati.", "Bevor du übereilt handelst, schau genau hin und prüfe die Wirklichkeit."),
            ["البِئْرِ", "السَّمَاءِ"],
            [
                ("Wähle das richtige Prädikat für «اللَّيْلَةُ» (weiblich):", "اخْتَرِ الخَبَرَ المُنَاسِبَ:", "اللَّيْلَةُ ______.", ["صَافٍ", "صَافِيَةٌ", "الصَّافِيَةُ"], 1, "اللَّيْلَةُ ist weiblich (ـة), also braucht das Prädikat ebenfalls ـة ohne الـ.", "اللَّيْلَةُ مُؤَنَّثٌ فَالخَبَرُ مُؤَنَّثٌ نَكِرَةٌ."),
                ("Was bedeutet «البِئْرُ العَمِيقَةُ»?", "مَا مَعْنَى «البِئْرُ العَمِيقَةُ»؟", "تَرْجِمِ العِبَارَةَ:", ["Der tiefe Brunnen", "Der Brunnen ist tief", "Ein alter Brunnen"], 0, "Beide Wörter haben الـ → Nomen + Adjektiv („der tiefe Brunnen“).", "المَوْصُوفُ وَالصِّفَةُ مَعْرِفَتَانِ بِـ(الـ)."),
                ("Ergänze: „Der Vollmond ist schön“:", "أَكْمِلِ الجُمْلَةَ:", "القَمَرُ الكَامِلُ ______.", ["جَمِيلٌ", "الجَمِيلُ", "جَمِيلَةٌ"], 0, "جَمِيلٌ ist das Prädikat (ohne الـ, männlich wie القَمَرُ).", "جَمِيلٌ هُوَ الخَبَرُ النَّكِرَةُ."),
            ],
            [
                ("Was sah Nasreddin im Brunnen?", "مَاذَا رَأَى جُحَا فِي البِئْرِ؟", ["Das Spiegelbild des Mondes", "Einen goldenen Fisch", "Seine Schuhe"], ["صُورَةَ القَمَرِ", "سَمَكَةً ذَهَبِيَّةً", "حِذَاءَهُ"], 0),
                ("Warum dachte er am Ende, er hätte den Mond gerettet?", "لِمَاذَا ظَنَّ أَنَّهُ أَنْقَذَ القَمَرَ؟", ["Weil er auf dem Rücken lag und den Mond am Himmel sah", "Weil der Brunnen leer wurde", "Weil der Nachbar es sagte"], ["لِأَنَّهُ سَقَطَ عَلَى ظَهْرِهِ وَرَأَى القَمَرَ فِي السَّمَاءِ", "لِأَنَّ البِئْرَ جَفَّتْ", "لِأَنَّ الجَارَ أَخْبَرَهُ"], 0),
            ],
        ),
        (
            "حِمَارُ جُحَا وَالكِيسُ الثَّقِيلُ",
            "Der schwere Sack auf dem Esel",
            "donkey",
            [
                ("الطَّرِيقُ إِلَى القَرْيَةِ طَوِيلٌ، وَكِيسُ القَمْحِ ثَقِيلٌ جِدًّا.", "aṭ-ṭarīqu ilā l-qaryati ṭawīlun, wa-kīsu l-qamḥi thaqīlun dschiddan.", "Der Weg ins Dorf ist lang und der Weizensack ist sehr schwer.", "Zwei Nominalsätze"),
                ("رَكِبَ جُحَا حِمَارَهُ الصَّغِيرَ وَحَمَلَ الكِيسَ الثَّقِيلَ فَوْقَ كَتِفِهِ.", "rakiba dschuḥā ḥimārahu ṣ-ṣaghīra wa-ḥamala l-kīsa th-thaqīla fauqa katifihi.", "Nasreddin ritt auf seinem kleinen Esel und trug den schweren Sack auf seiner eigenen Schulter.", "Adjektiv الثَّقِيلَ"),
                ("تَعَجَّبَ صَدِيقُهُ وَقَالَ: لِمَاذَا الكِيسُ عَلَى كَتِفِكَ يَا جُحَا؟", "taʿaddschaba ṣadīquhu wa-qāla: li-mādhā l-kīsu ʿalā katifika yā dschuḥā?", "Sein Freund staunte und fragte: Warum ist der Sack auf deiner Schulter, Nasreddin?", "Fragesatz"),
                ("أَجَابَ جُحَا: الحِمَارُ مِسْكِينٌ وَتَعِبٌ، يَكْفِي أَنَّهُ يَحْمِلُنِي أَنَا!", "adschāba dschuḥā: al-ḥimāru miskīnun wa-taʿibun, yakfī annahu yaḥmilunī anā!", "Nasreddin antwortete: Der Esel ist arm und müde – es reicht doch, dass er mich trägt!", "Nominalsatz + Pointe"),
            ],
            ("النِّيَّةُ الطَّيِّبَةُ تَحْتَاجُ أَيْضًا إِلَى تَفْكِيرٍ سَلِيمٍ.", "an-niyyatu ṭ-ṭayyibatu taḥtādschu ayḍan ilā tafkīrin salīmin.", "Eine gute Absicht braucht auch klares Nachdenken."),
            ["الطَّرِيقُ", "الحِمَارُ"],
            [
                ("Ergänze den Nominalsatz: „Der Weg ist lang“", "أَكْمِلِ الجُمْلَةَ:", "الطَّرِيقُ ______.", ["طَوِيلٌ", "الطَّوِيلُ", "طَوِيلَةٌ"], 0, "الطَّرِيقُ ist maskulin; das Prädikat steht ohne الـ.", "خَبَرٌ مُذَكَّرٌ نَكِرَةٌ."),
                ("Ergänze die Wortgruppe „der schwere Sack“:", "أَكْمِلِ الصِّفَةَ:", "الكِيسُ ______", ["ثَقِيلٌ", "الثَّقِيلُ", "الثَّقِيلَةُ"], 1, "Mit الـ bei beiden Wörtern heißt es „der schwere Sack“.", "تُطَابِقُ الصِّفَةُ المَوْصُوفَ بِـ(الـ)."),
                ("Welche Übersetzung passt zu «الحِمَارُ تَعِبٌ»?", "مَا مَعْنَى «الحِمَارُ تَعِبٌ»؟", "اخْتَرِ المَعْنَى:", ["Der Esel ist müde", "Der müde Esel", "Ein schneller Esel"], 0, "Subjekt mit الـ + unbestimmtes Adjektiv = ganzer Satz mit „ist“.", "جُمْلَةٌ اسْمِيَّةٌ تَامَّةٌ."),
            ],
            [
                ("Wo trägt Nasreddin den schweren Sack?", "أَيْنَ يَحْمِلُ جُحَا الكِيسَ الثَّقِيلَ؟", ["Auf seiner eigenen Schulter", "In einem Wagen", "In der Hand des Freundes"], ["فَوْقَ كَتِفِهِ", "فِي عَرَبَةٍ", "فِي يَدِ صَدِيقِهِ"], 0),
                ("Warum trägt Nasreddin den Sack auf der Schulter?", "لِمَاذَا يَحْمِلُ جُحَا الكِيسَ عَلَى كَتِفِهِ؟", ["Er will dem müden Esel Gewicht abnehmen", "Der Sack ist leer", "Er hat keinen Esel"], ["لِيُخَفِّفَ عَنِ الحِمَارِ التَّعِبِ", "الكِيسُ فَارِغٌ", "لَيْسَ عِنْدَهُ حِمَارٌ"], 0),
            ],
        ),
        (
            "حَسَاءُ الحَسَاءِ",
            "Die Suppe von der Suppe",
            "coins_soup",
            [
                ("جَاءَ ضَيْفٌ إِلَى بَيْتِ جُحَا مَعَ بَطَّةٍ سَمِينَةٍ، فَطَبَخَ جُحَا حَسَاءً لَذِيذًا.", "dschāʾa ḍayfun ilā bayti dschuḥā maʿa baṭṭatin samīnatin, fa-ṭabakha dschuḥā ḥasāʾan ladhīdhan.", "Ein Gast kam mit einer fetten Ente zu Nasreddins Haus, und Nasreddin kochte eine leckere Suppe.", "Unbestimmte Adjektive"),
                ("فِي اليَوْمِ التَّالِي جَاءَ صَدِيقُ الضَّيْفِ، وَبَعْدَهُ جَاءَ جَارُ صَدِيقِ الضَّيْفِ!", "fī l-yaumi t-tālī dschāʾa ṣadīqu ḍ-ḍayfi, wa-baʿdahu dschāʾa dschāru ṣadīqi ḍ-ḍayfi!", "Am nächsten Tag kam der Freund des Gastes, und danach der Nachbar vom Freund des Gastes!", "Wortgruppe اليَوْمِ التَّالِي"),
                ("أَحْضَرَ جُحَا وِعَاءً كَبِيرًا مَلِيئًا بِالمَاءِ السَّاخِنِ فَقَط.", "aḥḍara dschuḥā wiʿāʾan kabīran malīʾan bi-l-māʾi s-sākhini faqaṭ.", "Nasreddin brachte eine große Schüssel voll mit reinem heißem Wasser.", "المَاءِ السَّاخِنِ"),
                ("تَذَوَّقَ الرَّجُلُ وَقَالَ: هَذَا مَاءٌ! فَأَجَابَ جُحَا: هَذَا حَسَاءُ حَسَاءِ البَطَّةِ!", "tadhawwaqa r-radschulu wa-qāla: hādhā māʾun! fa-adschāba dschuḥā: hādhā ḥasāʾu ḥasāʾi l-baṭṭati!", "Der Mann probierte und rief: Das ist Wasser! Nasreddin erwiderte: Das ist die Suppe von der Suppe der Ente!", "Nominalsatz هَذَا مَاءٌ"),
            ],
            ("الكَرَمُ جَمِيلٌ، لَكِنَّ اسْتِغْلَالَ الكَرَمِ غَيْرُ مَقْبُولٍ.", "al-karamu dschamīlun, lākinna stighlāla l-karami ghayru maqbūlin.", "Großzügigkeit ist schön, aber man sollte sie nicht ausnutzen."),
            ["حَسَاءً", "المَاءِ"],
            [
                ("Wähle das passende Adjektiv zu «بَطَّةٍ» (weiblich, unbestimmt):", "اخْتَرِ الصِّفَةَ المُنَاسِبَةَ:", "بَطَّةٌ ______", ["سَمِينَةٌ", "سَمِينٌ", "السَّمِينَةُ"], 0, "Unbestimmt + weiblich → سَمِينَةٌ.", "نَكِرَةٌ وَمُؤَنَّثَةٌ."),
                ("Ergänze: „heißes Wasser“ (bestimmt):", "أَكْمِلْ:", "المَاءُ ______", ["سَاخِنٌ", "السَّاخِنُ", "سَاخِنَةٌ"], 1, "Mit الـ bei beiden Wörtern = „das heiße Wasser“.", "المَوْصُوفُ وَالصِّفَةُ مَعْرِفَتَانِ."),
                ("Welcher Satz ist ein vollständiger Nominalsatz?", "أَيُّ جُمْلَةٍ اسْمِيَّةٍ تَامَّةٍ؟", "اخْتَرْ:", ["الكَرَمُ جَمِيلٌ", "الكَرَمُ الجَمِيلُ", "كَرَمٌ الجَمِيلُ"], 0, "الكَرَمُ (bestimmt) + جَمِيلٌ (unbestimmt) = „Großzügigkeit ist schön“.", "مُبْتَدَأٌ مَعْرِفَةٌ + خَبَرٌ نَكِرَةٌ."),
            ],
            [
                ("Was servierte Nasreddin dem dritten ungebetenen Besucher?", "مَاذَا قَدَّمَ جُحَا لِلزَّائِرِ الثَّالِثِ؟", ["Eine Schüssel mit reinem heißen Wasser", "Frischen Reis", "Eine ganze Ente"], ["وِعَاءً مِنَ المَاءِ السَّاخِنِ فَقَط", "أَرُزًّا طَازَجًا", "بَطَّةً كَامِلَةً"], 0),
                ("Wie nannte Nasreddin das heiße Wasser witzig?", "مَاذَا سَمَّى جُحَا المَاءَ السَّاخِنَ؟", ["Die Suppe von der Suppe der Ente", "Königlichen Tee", "Kalte Limonade"], ["حَسَاءَ حَسَاءِ البَطَّةِ", "شَايًا مَلَكِيًّا", "عَصِيرًا بَارِدًا"], 0),
            ],
        ),
        (
            "اللِّصُّ فِي البَيْتِ الفَارِغِ",
            "Der Dieb im leeren Haus",
            "lantern",
            [
                ("فِي لَيْلَةٍ هَادِئَةٍ، دَخَلَ لِصٌّ غَرِيبٌ بَيْتَ جُحَا الصَّغِيرَ.", "fī laylatin hādiʾatin, dakhala liṣṣun gharībun bayta dschuḥā ṣ-ṣaghīra.", "In einer ruhigen Nacht schlich ein fremder Dieb in Nasreddins kleines Haus.", "Adjektive هَادِئَةٍ / غَرِيبٌ"),
                ("بَحَثَ اللِّصُّ فِي الغُرْفَةِ المُظْلِمَةِ عَنْ ذَهَبٍ أَوْ نُقُودٍ.", "baḥatha l-liṣṣu fī l-ghurfati l-muẓlimati ʿan dhahabin au nuqūdin.", "Der Dieb suchte im dunklen Zimmer nach Gold oder Geld.", "الغُرْفَةِ المُظْلِمَةِ"),
                ("جُحَا كَانَ مُسْتَيْقِظًا وَهَادِئًا تَحْتَ الغِطَاءِ الدَّافِئِ.", "dschuḥā kāna mustayqiẓan wa-hādiʾan taḥta l-ghiṭāʾi d-dāfiʾi.", "Nasreddin war wach und ruhig unter seiner warmen Decke.", "الغِطَاءِ الدَّافِئِ"),
                ("قَالَ جُحَا بِابْتِسَامَةٍ: إِذَا وَجَدْتَ شَيْئًا فِي الظَّلَامِ فَأَيْقِظْنِي، فَأَنَا أَبْحَثُ مُنْذُ سَنَةٍ!", "qāla dschuḥā bi-btisāmatin: idhā wadschadta schayʾan fī ẓ-ẓalāmi fa-ayqiẓnī, fa-anā abḥathu mundhu sanatin!", "Nasreddin sagte lächelnd: Wenn du im Dunkeln etwas findest, weck mich – ich suche schon seit einem Jahr!", "Pointe!"),
            ],
            ("الضَّحِكُ وَالهُدُوءُ أَقْوَى مِنَ الخَوْفِ.", "aḍ-ḍaḥiku wa-l-hudūʾu aqwā mina l-khaufi.", "Humor und Gelassenheit sind stärker als Angst."),
            ["لِصٌّ", "الظَّلَامِ"],
            [
                ("Wähle das richtige weibliche Adjektiv zu «الغُرْفَةُ»:", "اخْتَرِ الصِّفَةَ المُنَاسِبَةَ:", "الغُرْفَةُ ______", ["المُظْلِمَةُ", "المُظْلِمُ", "مُظْلِمٌ"], 0, "الغُرْفَةُ ist bestimmt und weiblich → المُظْلِمَةُ.", "مَعْرِفَةٌ وَمُؤَنَّثَةٌ."),
                ("Was bedeutet «لَيْلَةٌ هَادِئَةٌ»?", "مَا مَعْنَى «لَيْلَةٌ هَادِئَةٌ»؟", "اخْتَرْ:", ["Eine ruhige Nacht", "Die ruhige Nacht", "Die Nacht ist lang"], 0, "Beide Wörter sind unbestimmt (ohne الـ) → „eine ruhige Nacht“.", "كِلَاهُمَا نَكِرَةٌ."),
                ("Ergänze den Nominalsatz: „Das Haus ist leer“:", "أَكْمِلْ:", "البَيْتُ ______.", ["فَارِغٌ", "الفَارِغُ", "فَارِغَةٌ"], 0, "Subjekt mit الـ + unbestimmtes maskulines Prädikat فَارِغٌ.", "خَبَرٌ مُذَكَّرٌ نَكِرَةٌ."),
            ],
            [
                ("Wonach suchte der Dieb in Nasreddins Haus?", "عَمَّا بَحَثَ اللِّصُّ فِي بَيْتِ جُحَا؟", ["Nach Gold oder Geld", "Nach einem Esel", "Nach Büchern"], ["عَنْ ذَهَبٍ أَوْ نُقُودٍ", "عَنْ حِمَارٍ", "عَنْ كُتُبٍ"], 0),
                ("Was sagte Nasreddin dem Dieb lächelnd?", "مَاذَا قَالَ جُحَا لِلِّصِّ؟", ["Weck mich, wenn du was findest!", "Ruf die Polizei!", "Koch mir Tee!"], ["أَيْقِظْنِي إِذَا وَجَدْتَ شَيْئًا!", "اتَّصِلْ بِالشُّرْطَةِ!", "أَعِدَّ لِي الشَّايَ!"], 0),
            ],
        ),
    ],
    "unit2_past": [
        (
            "القِدْرُ الَّتِي وَلَدَتْ",
            "Der geliehene Kochtopf, der ein Baby bekam",
            "pot",
            [
                ("اسْتَعَارَ جُحَا قِدْرًا كَبِيرَةً مِنْ جَارِهِ الغَنِيِّ.", "istaʿāra dschuḥā qidran kabīratan min dschārihi l-ghaniyyi.", "Nasreddin lieh sich einen großen Kochtopf von seinem reichen Nachbarn.", "Verb am Anfang (اسْتَعَارَ)"),
                ("بَعْدَ أُسْبُوعٍ أَعَادَ جُحَا القِدْرَ وَبِدَاخِلِهَا قِدْرٌ صَغِيرَةٌ، وَقَالَ: لَقَدْ وَلَدَتْ قِدْرُكَ!", "baʿda usbūʿin aʿāda dschuḥā l-qidra wa-bi-dākhilihā qidrun ṣaghīratun, wa-qāla: laqad waladat qidruka!", "Nach einer Woche gab Nasreddin den Topf mit einem kleinen Töpfchen darin zurück und sagte: Dein Topf hat geboren!", "Vergangenheit weiblich (وَلَدَتْ)"),
                ("فَرِحَ الجَارُ الطَّمَّاعُ وَأَخَذَ القِدْرَيْنِ بِلَا تَفْكِيرٍ.", "fariḥa l-dschāru ṭ-ṭammāʿu wa-akhadha l-qidrayni bi-lā tafkīrin.", "Der gierige Nachbar freute sich und nahm beide Töpfe ohne nachzudenken.", "فَرِحَ / أَخَذَ"),
                ("ثُمَّ اسْتَعَارَهَا جُحَا مَرَّةً أُخْرَى وَقَالَ بَعْدَ شَهْرٍ: أَنَا آسِفٌ، لَقَدْ مَاتَتِ القِدْرُ! فَمَنْ يُصَدِّقُ الوِلَادَةَ يُصَدِّقُ المَوْتَ!", "thumma staʿārahā dschuḥā marratan ukhrā wa-qāla baʿda schahrin: anā āsifun, laqad mātati l-qidru! fa-man yuṣaddiqu l-wilādata yuṣaddiqu l-mauta!", "Dann lieh Nasreddin ihn erneut und sagte nach einem Monat: Tut mir leid, der Topf ist gestorben! Wer an die Geburt glaubt, muss auch an den Tod glauben!", "مَاتَتْ + Pointe"),
            ],
            ("الطَّمَعُ يُعْمِي العَقْلَ وَيُضِيعُ المَالَ.", "aṭ-ṭamaʿu yuʿmī l-ʿaqla wa-yuḍīʿu l-māla.", "Gier macht blind und lässt am Ende alles verlieren."),
            ["قِدْرًا", "مَاتَتِ"],
            [
                ("Welche Vergangenheitsform passt zu «القِدْرُ» (weiblich)?", "اخْتَرِ الفِعْلَ المَاضِيَ المُنَاسِبَ:", "______ القِدْرُ قِدْرًا صَغِيرَةً.", ["وَلَدَ", "وَلَدَتْ", "وَلَدُوا"], 1, "Weibliches Subjekt (القِدْرُ) braucht die Endung ـتْ → وَلَدَتْ.", "الفَاعِلُ مُؤَنَّثٌ فَنُضِيفُ تَاءَ التَّأْنِيثِ (ـتْ)."),
                ("Was bedeutet die Endung ـتُ in «أَخَذْتُ»?", "عَلَى مَنْ تَدُلُّ التَّاءُ فِي «أَخَذْتُ»؟", "اخْتَرِ الضَّمِيرَ:", ["Ich (أَنَا)", "Er (هُوَ)", "Sie Pl. (هُمْ)"], 0, "ـتُ mit Damma bedeutet immer „ich“ in der Vergangenheit.", "تَاءُ الفَاعِلِ المَضْمُومَةُ تَدُلُّ عَلَى المُتَكَلِّمِ (أَنَا)."),
                ("Wähle die typische arabische Wortstellung (VSO):", "اخْتَرِ التَّرْتِيبَ الفِعْلِيَّ الصَّحِيحَ:", "„Der Nachbar freute sich“:", ["فَرِحَ الجَارُ", "الجَارُ فَرِحَتْ", "فَرِحُوا الجَارُ"], 0, "Verbalsatz: Verb (فَرِحَ) vor dem maskulinen Subjekt (الجَارُ).", "فِعْلٌ + فَاعِلٌ مُذَكَّرٌ."),
            ],
            [
                ("Warum gab der Nachbar Nasreddin den Topf gern ein zweites Mal?", "لِمَاذَا أَعْطَى الجَارُ القِدْرَ مَرَّةً ثَانِيَةً؟", ["Weil er gierig war und wieder ein Töpfchen erwartete", "Weil der Topf kaputt war", "Weil er wegziehen wollte"], ["لِأَنَّهُ طَمَّاعٌ وَتَوَقَّعَ قِدْرًا جَدِيدَةً", "لِأَنَّ القِدْرَ مَكْسُورَةٌ", "لِأَنَّهُ سَيُسَافِرُ"], 0),
                ("Was antwortete Nasreddin, als der Nachbar nicht glaubte, dass der Topf starb?", "مَا حُجَّةُ جُحَا عِنْدَمَا قَالَ إِنَّ القِدْرَ مَاتَتْ؟", ["Wer glaubt, dass ein Topf gebärt, muss auch glauben, dass er stirbt", "Er hat ihn im Meer verloren", "Er hat ihn verkauft"], ["مَنْ يُصَدِّقُ الوِلَادَةَ يُصَدِّقُ المَوْتَ", "ضَاعَتْ فِي البَحْرِ", "بَاعَهَا فِي السُّوقِ"], 0),
            ],
        ),
        (
            "الحِمَارُ لَيْسَ هُنَا!",
            "„Mein Esel ist nicht da!“",
            "donkey",
            [
                ("طَرَقَ جَارٌ بَابَ جُحَا وَطَلَبَ أَنْ يَسْتَعِيرَ حِمَارَهُ.", "ṭaraqa dschārun bāba dschuḥā wa-ṭalaba an yastaʿīra ḥimārahu.", "Ein Nachbar klopfte an Nasreddins Tür und bat darum, seinen Esel auszuleihen.", "طَرَقَ / طَلَبَ"),
                ("قَالَ جُحَا: آسِفٌ يَا جَارِي، أَخَذَ أَخِي الحِمَارَ إِلَى السُّوقِ!", "qāla dschuḥā: āsifun yā dschārī, akhadha akhī l-ḥimāra ilā s-sūqi!", "Nasreddin sagte: Tut mir leid, Nachbar, mein Bruder hat den Esel zum Markt mitgenommen!", "أَخَذَ أَخِي"),
                ("فَجْأَةً نَهَقَ الحِمَارُ بِصَوْتٍ عَالٍ دَاخِلَ الحَظِيرَةِ!", "fadschʾatan nahaqa l-ḥimāru bi-ṣautin ʿālin dākhila l-ḥaẓīrati!", "Plötzlich schrie der Esel laut drinnen im Stall: I-aaah!", "نَهَقَ الحِمَارُ"),
                ("قَالَ الجَارُ: أَسْمَعُ حِمَارَكَ! فَغَضِبَ جُحَا وَقَالَ: عَجِيبٌ! هَلْ تُصَدِّقُ الحِمَارَ وَتُكَذِّبُ لِحْيَتِي البَيْضَاءَ؟", "qāla l-dschāru: asmaʿu ḥimāraka! fa-ghaḍiba dschuḥā wa-qāla: ʿadschībun! hal tuṣaddiqu l-ḥimāra wa-tukadhdhibu liḥyatī l-bayḍāʾa?", "Der Nachbar rief: Ich höre deinen Esel! Nasreddin sagte entrüstet: Unglaublich! Glaubst du etwa dem Esel mehr als meinem weißen Bart?", "Pointe!"),
            ],
            ("الكَذِبُ يَنْكَشِفُ سَرِيعًا وَلَوْ بِلَحْظَةٍ وَاحِدَةٍ.", "al-kadhibu yankaschifu sarīʿan wa-lau bi-laḥẓatin wāḥidatin.", "Eine Ausrede fliegt oft schneller auf, als man denkt."),
            ["حِمَارَهُ", "لِحْيَتِي"],
            [
                ("Konjugiere «طَرَقَ» (klopfen) für „ich habe geklopft“:", "صَرِّفْ «طَرَقَ» مَعَ (أَنَا):", "أَنَا ______ البَابَ.", ["طَرَقْتُ", "طَرَقَتْ", "طَرَقُوا"], 0, "Für أَنَا (ich) hängt man ـتُ an den Stamm.", "مَعَ (أَنَا) نُضِيفُ (ـتُ)."),
                ("Wähle das passende Verb für «أَخِي» (mein Bruder, maskulin):", "اخْتَرِ الفِعْلَ الصَّحِيحَ:", "______ أَخِي الحِمَارَ.", ["أَخَذَ", "أَخَذَتْ", "أَخَذْتُ"], 0, "أَخِي = er (3. Person maskulin Singular) → Grundform أَخَذَ.", "الفَاعِلُ مُفْرَدٌ مُذَكَّرٌ غَائِبٌ."),
                ("Was bedeutet «قُلْنَا»?", "مَا مَعْنَى «قُلْنَا»؟", "اخْتَرِ المَعْنَى:", ["Wir sagten", "Er sagte", "Sie sagte"], 0, "Die Endung ـنَا steht in der Vergangenheit immer für „wir“ (نَحْنُ).", "الضَّمِيرُ (نَا) يَدُلُّ عَلَى (نَحْنُ)."),
            ],
            [
                ("Was verriet Nasreddins Ausrede sofort?", "مَاذَا كَشَفَ عُذْرَ جُحَا فَوْرًا؟", ["Der Esel schrie laut im Stall", "Der Bruder kam herein", "Der Nachbar öffnete die Tür"], ["نَهَقَ الحِمَارُ بِصَوْتٍ عَالٍ", "دَخَلَ أَخُوهُ", "فَتَحَ الجَارُ البَابَ"], 0),
                ("Worauf berief sich Nasreddin scherzhaft?", "بِمَاذَا احْتَجَّ جُحَا بِطَرَافَةٍ؟", ["Auf seinen ehrwürdigen weißen Bart", "Auf einen Vertrag", "Auf das Wetter"], ["بِلِحْيَتِهِ البَيْضَاءِ", "بِعَقْدٍ مَكْتُوبٍ", "بِالطَّقْسِ"], 0),
            ],
        ),
        (
            "مِسْمَارُ جُحَا المَشْهُورُ",
            "Der berühmte Nagel von Nasreddin",
            "coat_feast",
            [
                ("بَاعَ جُحَا بَيْتَهُ لِتَاجِرٍ، وَشَرَطَ أَنْ يَبْقَى مِسْمَارٌ وَاحِدٌ فِي الحَائِطِ مِلْكًا لَهُ.", "bāʿa dschuḥā baytahu li-tādschirin, wa-scharaṭa an yabqā mismārun wāḥidun fī l-ḥāʾiṭi milkan lahu.", "Nasreddin verkaufte sein Haus an einen Kaufmann unter der Bedingung, dass ein einziger Nagel in der Wand ihm blieb.", "بَاعَ / شَرَطَ"),
                ("وَافَقَ التَّاجِرُ وَظَنَّ أَنَّ المِسْمَارَ أَمْرٌ بَسِيطٌ.", "wāfaqa t-tādschiru wa-ẓanna anna l-mismāra amrun basīṭun.", "Der Kaufmann stimmte zu und dachte, ein Nagel sei eine Kleinigkeit.", "وَافَقَ / ظَنَّ"),
                ("بَعْدَ أَيَّامٍ زَارَ جُحَا البَيْتَ كُلَّ سَاعَةٍ لِيَعَلِّقَ مِعْطَفَهُ وَحَقِيبَتَهُ عَلَى مِسْمَارِهِ!", "baʿda ayyāmin zāra dschuḥā l-bayta kulla sāʿatin li-yuʿalliqa miʿṭafahu wa-ḥaqībatahu ʿalā mismārihi!", "Nach einigen Tagen besuchte Nasreddin das Haus jede Stunde, um Mantel und Tasche an seinen Nagel zu hängen!", "زَارَ جُحَا"),
                ("تَعِبَ التَّاجِرُ وَتَرَكَ البَيْتَ لِجُحَا، فَصَارَ «مِسْمَارُ جُحَا» مَثَلًا مَشْهُورًا!", "taʿiba t-tādschiru wa-taraka l-bayta li-dschuḥā, fa-ṣāra «mismāru dschuḥā» mathalan maschhūran!", "Der Kaufmann wurde es leid und überließ das Haus wieder Nasreddin – so wurde „Nasreddins Nagel“ ein berühmtes Sprichwort!", "تَرَكَ / صَارَ"),
            ],
            ("اقْرَأِ الشُّرُوطَ الصَّغِيرَةَ جَيِّدًا قَبْلَ أَنْ تُوَافِقَ.", "iqraʾi sch-schurūṭa ṣ-ṣaghīrata dschayyidan qabla an tuwāfiqa.", "Lies auch das Kleingedruckte genau, bevor du zustimmst."),
            ["مِسْمَارٌ", "التَّاجِرُ"],
            [
                ("Wähle die Vergangenheitsform für „wir verkauften“ (بَاعَ):", "اخْتَرِ الصِّيغَةَ الصَّحِيحَةَ:", "نَحْنُ ______ البَيْتَ.", ["بِعْنَا", "بَاعَ", "بَاعَتْ"], 0, "Mit نَحْنُ (wir) endet das Verb auf ـنَا → بِعْنَا.", "مَعَ (نَحْنُ) نُضِيفُ (نَا)."),
                ("Wähle die passende Form für „sie (Pl.) besuchten“:", "صَرِّفْ «زَارَ» مَعَ (هُمْ):", "هُمْ ______ البَيْتَ.", ["زَارُوا", "زَارَ", "زُرْتُ"], 0, "3. Person Plural maskulin endet auf ـوا → زَارُوا.", "وَاوُ الجَمَاعَةِ لِلْجَمْعِ المُذَكَّرِ."),
                ("Was bedeutet «تَرَكَ التَّاجِرُ البَيْتَ»?", "مَا مَعْنَى «تَرَكَ التَّاجِرُ البَيْتَ»؟", "اخْتَرْ:", ["Der Kaufmann verließ das Haus", "Der Kaufmann kaufte das Haus", "Nasreddin baute das Haus"], 0, "تَرَكَ = verließ/überließ, التَّاجِرُ = der Kaufmann (Subjekt), البَيْتَ = das Haus (Objekt).", "تَرَكَ (فعل) + التَّاجِرُ (فاعل) + البَيْتَ (مفعول به)."),
            ],
            [
                ("Was behielt Nasreddin beim Hausverkauf für sich?", "مَاذَا أَبْقَى جُحَا مِلْكًا لَهُ فِي البَيْتِ؟", ["Einen einzigen Nagel in der Wand", "Den Garten", "Das Dach"], ["مِسْمَارًا وَاحِدًا فِي الحَائِطِ", "الحَدِيقَةَ", "السَّطْحَ"], 0),
                ("Warum gab der Kaufmann das Haus am Ende wieder auf?", "لِمَاذَا تَرَكَ التَّاجِرُ البَيْتَ فِي النِّهَايَةِ؟", ["Weil Nasreddin ständig wegen seines Nagels kam", "Weil es regnete", "Weil der Nagel herunterfiel"], ["لِأَنَّ جُحَا زَارَ البَيْتَ كُلَّ سَاعَةٍ بِسَبَبِ المِسْمَارِ", "بِسَبَبِ المَطَرِ", "لِأَنَّ المِسْمَارَ سَقَطَ"], 0),
            ],
        ),
        (
            "الخُطْبَةُ الذَّكِيَّةُ",
            "Die kluge Rede in drei Tagen",
            "court_judge",
            [
                ("صَعِدَ جُحَا المِنْبَرَ يَوْمَ الجُمُعَةِ وَسَأَلَ النَّاسَ: هَلْ تَعْرِفُونَ مَاذَا سَأَقُولُ؟", "ṣaʿida dschuḥā l-minbara yauma l-dschumuʿati wa-saʾala n-nāsa: hal taʿrifūna mādhā sa-aqūlu?", "Nasreddin stieg am Freitag auf das Rednerpult und fragte die Leute: Wisst ihr, was ich sagen werde?", "صَعِدَ / سَأَلَ"),
                ("قَالُوا: لَا نَعْرِفُ! فَقَالَ جُحَا: مَنْ لَا يَعْرِفُ لَا فَائِدَةَ مِنَ الكَلَامِ مَعَهُ! وَنَزَلَ.", "qālū: lā naʿrifu! fa-qāla dschuḥā: man lā yaʿrifu lā fāʾidata mina l-kalāmi maʿahu! wa-nazala.", "Sie sagten: Wir wissen es nicht! Da sagte Nasreddin: Mit wem es nicht weiß, lohnt das Reden nicht – und stieg herab.", "قَالُوا (Plural!)"),
                ("فِي الأُسْبُوعِ التَّالِي سَأَلَهُمْ نَفْسَ السُّؤَالِ، فَقَالُوا: نَعَمْ، نَعْرِفُ! فَقَالَ: مَا دُمْتُمْ تَعْرِفُونَ فَلَا حَاجَةَ لِلْكَلَامِ!", "fī l-usbūʿi t-tālī saʾalahum nafsa s-suʾāli, fa-qālū: naʿam, naʿrifu! fa-qāla: mā dumtum taʿrifūna fa-lā ḥādschata li-l-kalāmi!", "In der nächsten Woche fragte er dasselbe, und sie sagten: Ja, wir wissen es! Da sagte er: Wenn ihr es schon wisst, muss ich es nicht sagen!", "سَأَلَهُمْ"),
                ("فِي المَرَّةِ الثَّالِثَةِ قَالَ نِصْفُهُمْ «نَعَمْ» وَنِصْفُهُمْ «لَا»، فَقَالَ جُحَا: إِذَنْ لِيُخْبِرِ الَّذِينَ يَعْرِفُونَ الَّذِينَ لَا يَعْرِفُونَ!", "fī l-marrati th-thālithati qāla niṣfuhum «naʿam» wa-niṣfuhum «lā», fa-qāla dschuḥā: idhan li-yukhbir alladhīna yaʿrifūna alladhīna lā yaʿrifūna!", "Beim dritten Mal rief die Hälfte „Ja“ und die Hälfte „Nein“. Da lächelte Nasreddin: Dann mögen die, die es wissen, es denen erzählen, die es nicht wissen!", "Pointe!"),
            ],
            ("الذَّكَاءُ وَسُرْعَةُ البَدِيهَةِ يُخْرِجَانِ الإِنْسَانَ مِنْ أَصْعَبِ المَوَاقِفِ.", "adh-dhakāʾu wa-surʿatu l-badīhati yukhridschāni l-insāna min aṣʿabi l-mawāqifi.", "Schlagfertigkeit hilft aus den kniffligsten Situationen."),
            ["النَّاسَ", "نِصْفُهُمْ"],
            [
                ("Wähle die richtige Form: „Die Leute sagten“ (Verb nach Subjekt):", "اخْتَرِ الصِّيغَةَ الصَّحِيحَةَ:", "النَّاسُ ______: نَعَمْ!", ["قَالُوا", "قَالَ", "قَالَتْ"], 0, "Steht das Verb NACH dem Plural-Subjekt (النَّاسُ), bekommt es ـوا (قَالُوا).", "بَعْدَ الجَمْعِ نُضِيفُ وَاوَ الجَمَاعَةِ."),
                ("Was bedeutet «سَأَلْتُكَ»?", "مَا مَعْنَى «سَأَلْتُكَ»؟", "اخْتَرْ:", ["Ich fragte dich", "Du fragtest mich", "Er fragte ihn"], 0, "ـتُ = ich, ـكَ = dich → „Ich fragte dich“.", "ـتُ (أنا) + ـكَ (أنتَ)."),
                ("Wähle die Verb-vor-Subjekt-Form für «سَأَلَ» + «العُلَمَاءُ»:", "اخْتَرِ الصَّحِيحَ:", "______ العُلَمَاءُ جُحَا.", ["سَأَلَ", "سَأَلَتْ", "سَأَلْتُ"], 0, "Steht das Verb VOR dem maskulinen Plural-Subjekt, bleibt es im Singular: سَأَلَ العُلَمَاءُ!", "الفِعْلُ فِي البِدَايَةِ يَبْقَى مُفْرَدًا."),
            ],
            [
                ("Was antworteten die Zuhörer beim dritten Mal?", "مَاذَا أَجَابَ النَّاسُ فِي المَرَّةِ الثَّالِثَةِ؟", ["Die Hälfte sagte Ja, die Hälfte Nein", "Alle blieben stumm", "Alle gingen heim"], ["نِصْفُهُمْ «نَعَمْ» وَنِصْفُهُمْ «لَا»", "سَكَتَ الجَمِيعُ", "ذَهَبَ الجَمِيعُ"], 0),
                ("Was schlug Nasreddin am Ende vor?", "مَاذَا اقْتَرَحَ جُحَا فِي النِّهَايَةِ؟", ["Die Wissenden sollen es den anderen erzählen", "Alle sollen ein Buch schreiben", "Er redet zwei Stunden"], ["أَنْ يُخْبِرَ الَّذِينَ يَعْرِفُونَ الَّذِينَ لَا يَعْرِفُونَ", "أَنْ يَكْتُبُوا كِتَابًا", "أَنْ يَتَكَلَّمَ سَاعَتَيْنِ"], 0),
            ],
        ),
        (
            "الحِذَاءُ الضَّائِعُ وَالشُّكْرُ",
            "Die verlorenen Schuhe und die Dankbarkeit",
            "donkey",
            [
                ("ضَاعَ حِمَارُ جُحَا فِي السُّوقِ، فَبَحَثَ عَنْهُ طَوِيلًا وَلَمْ يَجِدْهُ.", "ḍāʿa ḥimāru dschuḥā fī s-sūqi, fa-baḥatha ʿanhu ṭawīlan wa-lam yadschidhu.", "Nasreddins Esel ging auf dem Markt verloren; er suchte lange nach ihm und fand ihn nicht.", "ضَاعَ / بَحَثَ"),
                ("ثُمَّ رَفَعَ يَدَيْهِ وَقَالَ بِفَرَحٍ: الحَمْدُ لِلَّهِ! الحَمْدُ لِلَّهِ!", "thumma rafaʿa yadayhi wa-qāla bi-faraḥin: al-ḥamdu li-llāhi! al-ḥamdu li-llāhi!", "Dann hob er seine Hände und rief fröhlich: Gott sei Dank! Gott sei Dank!", "رَفَعَ / قَالَ"),
                ("تَعَجَّبَ أَصْدِقَاؤُهُ وَقَالُوا: لِمَاذَا تَحْمَدُ اللَّهَ وَقَدْ ضَاعَ حِمَارُكَ؟", "taʿaddschaba aṣdiqāʾuhu wa-qālū: li-mādhā taḥmadu llāha wa-qad ḍāʿa ḥimāruka?", "Seine Freunde wunderten sich und fragten: Warum dankst du Gott, obwohl dein Esel weg ist?", "تَعَجَّبَ / قَالُوا"),
                ("ابْتَسَمَ جُحَا وَقَالَ: أَحْمَدُ اللَّهَ لِأَنَّنِي لَمْ أَكُنْ رَاكِبًا عَلَيْهِ، وَإِلَّا لَضِعْتُ مَعَهُ!", "ibtasama dschuḥā wa-qāla: aḥmadu llāha li-annanī lam akun rākiban ʿalayhi, wa-illā la-ḍiʿtu maʿahu!", "Nasreddin lächelte: Ich danke Gott, dass ich nicht auf ihm saß – sonst wäre ich ja mit ihm verloren gegangen!", "ضِعْتُ (ich!)"),
            ],
            ("النَّظَرُ إِلَى الجَانِبِ الإِيجَابِيِّ يَجْلِبُ السَّعَادَةَ.", "an-naẓaru ilā l-dschānibi l-īdschābiyyi yadschlibu s-saʿādata.", "Der Blick auf die positive Seite macht das Leben leichter."),
            ["حِمَارُ", "أَصْدِقَاؤُهُ"],
            [
                ("Konjugiere «بَحَثَ» (suchen) für „wir suchten“:", "صَرِّفْ «بَحَثَ» مَعَ (نَحْنُ):", "نَحْنُ ______ عَنِ الحِمَارِ.", ["بَحَثْنَا", "بَحَثَتْ", "بَحَثَ"], 0, "نَحْنُ (wir) + Vergangenheit → Endung ـنَا (بَحَثْنَا).", "مَعَ (نَحْنُ) نُضِيفُ (نَا)."),
                ("Welche Form bedeutet „sie (Sg.) lächelte“?", "اخْتَرْ «هِيَ ابْتَسَمَتْ»:", "هِيَ ______ بِفَرَحٍ.", ["ابْتَسَمَتْ", "ابْتَسَمَ", "ابْتَسَمْتُ"], 0, "Für هِيَ (sie Sg.) hängt man ـتْ an → ابْتَسَمَتْ.", "تَاءُ التَّأْنِيثِ السَّاكِنَةُ لِـ(هِيَ)."),
                ("Was bedeutet «ضِعْتُ»?", "مَا مَعْنَى «ضِعْتُ»؟", "اخْتَرْ:", ["Ich ging verloren", "Er ging verloren", "Wir gingen verloren"], 0, "Die Endung ـتُ zeigt eindeutig 1. Person Singular („ich“).", "التَّاءُ المَضْمُومَةُ لِلْمُتَكَلِّمِ (أَنَا)."),
            ],
            [
                ("Was war auf dem Markt passiert?", "مَاذَا حَدَثَ فِي السُّوقِ؟", ["Nasreddins Esel ging verloren", "Er fand Gold", "Er kaufte ein Haus"], ["ضَاعَ حِمَارُ جُحَا", "وَجَدَ ذَهَبًا", "اشْتَرَى بَيْتًا"], 0),
                ("Warum war Nasreddin trotzdem dankbar?", "لِمَاذَا شَكَرَ جُحَا اللَّهَ رَغْمَ ذَلِكَ؟", ["Weil er nicht auf dem Esel saß und nicht mitverloren ging", "Weil der Esel zu langsam war", "Weil er gern läuft"], ["لِأَنَّهُ لَمْ يَكُنْ رَاكِبًا عَلَيْهِ فَلَمْ يَضِعْ مَعَهُ", "لِأَنَّ الحِمَارَ بَطِيءٌ", "لِأَنَّهُ يُحِبُّ المَشْيَ"], 0),
            ],
        ),
    ],
    "unit3_present_neg": [
        (
            "لِمَاذَا يَرْكَبُ جُحَا بِالمَقْلُوبِ؟",
            "Warum Nasreddin rückwärts reitet",
            "donkey",
            [
                ("يَرْكَبُ جُحَا حِمَارَهُ وَوَجْهُهُ إِلَى الخَلْفِ وَتَلَامِيذُهُ يَمْشُونَ وَرَاءَهُ.", "yarkabu dschuḥā ḥimārahu wa-wadschhuhu ilā l-khalfi wa-talāmīdhuhu yamschūna warāʾahu.", "Nasreddin reitet auf seinem Esel mit dem Gesicht nach hinten, während seine Schüler hinter ihm gehen.", "Gegenwart يَرْكَبُ / يَمْشُونَ"),
                ("سَأَلَهُ طَالِبٌ: لِمَاذَا لَا تَجْلِسُ بِالشَّكْلِ العَادِيِّ يَا أُسْتَاذُ؟", "saʾalahu ṭālibun: li-mādhā lā tadschlisu bi-sch-schakli l-ʿādiyyi yā ustādhu?", "Ein Schüler fragte ihn: Warum sitzt du nicht normal herum, Meister?", "Verneinung لَا + تَجْلِسُ"),
                ("قَالَ جُحَا: لَوْ جَلَسْتُ إِلَى الأَمَامِ فَسَأُعْطِيكُمْ ظَهْرِي، وَهَذَا لَيْسَ مِنَ الأَدَبِ!", "qāla dschuḥā: lau dschalastu ilā l-amāmi fa-sa-uʿṭīkum ẓahrī, wa-hādhā laysa mina l-adabi!", "Nasreddin sagte: Säße ich nach vorn, würde ich euch den Rücken zukehren – und das ist nicht höflich!", "Zukunft سَـ + لَيْسَ"),
                ("وَهَكَذَا نَتَحَدَّثُ مَعًا وَجْهًا لِوَجْهٍ وَلَا أُدِيرُ ظَهْرِي لِأَحَدٍ!", "wa-hākadhā nataḥaddathu maʿan wadschhan li-wadschhin wa-lā udīru ẓahrī li-aḥadin!", "So sprechen wir von Angesicht zu Angesicht, und ich kehre niemandem den Rücken zu!", "نَتَحَدَّثُ / لَا أُدِيرُ"),
            ],
            ("احْتِرَامُ الآخَرِينَ لَهُ طُرُقٌ ذَكِيَّةٌ وَجَمِيلَةٌ.", "iḥtirāmu l-ākharīna lahu ṭuruqun dhakiyyatun wa-dschamīlatun.", "Respekt vor anderen zeigt sich oft auf überraschend kluge Weise."),
            ["حِمَارَهُ", "ظَهْرِي"],
            [
                ("Welche Verneinung passt zur Gegenwart «أَعْرِفُ»?", "اخْتَرْ أَدَاةَ النَّفْيِ المُنَاسِبَةَ:", "أَنَا ______ أَعْرِفُ الجَوَابَ.", ["لَا", "لَمْ", "لَيْسَ"], 0, "Für die Gegenwart („ich weiß nicht“) nutzt man لَا.", "لَا تَنْفِي الفِعْلَ المُضَارِعَ فِي الحَاضِرِ."),
                ("Bilde die Zukunft von «يَرْكَبُ» (er wird reiten):", "حَوِّلْ إِلَى المُسْتَقْبَلِ:", "غَدًا ______ جُحَا الحِمَارَ.", ["سَيَرْكَبُ", "لَمْ يَرْكَبْ", "رَكِبَ"], 0, "Einfach سَـ vor das Gegenwartsverb setzen → سَيَرْكَبُ!", "نُضِيفُ (سَـ) قَبْلَ المُضَارِعِ لِلْمُسْتَقْبَلِ."),
                ("Welches Wort verneint den Nominalsatz «هَذَا مِنَ الأَدَبِ»?", "اخْتَرْ نَفْيَ الجُمْلَةِ الاسْمِيَّةِ:", "هَذَا ______ مِنَ الأَدَبِ.", ["لَيْسَ", "لَمْ", "لَنْ"], 0, "لَيْسَ verneint Nominalsätze („ist nicht“).", "لَيْسَ تَنْفِي الجُمْلَةَ الاسْمِيَّةَ."),
            ],
            [
                ("Wie saß Nasreddin auf seinem Esel?", "كَيْفَ كَانَ جُحَا يَرْكَبُ حِمَارَهُ؟", ["Rückwärts mit dem Gesicht zu seinen Schülern", "Auf einem Stuhl", "Gar nicht"], ["بِالمَقْلُوبِ وَوَجْهُهُ نَحْوَ تَلَامِيذِهِ", "عَلَى كُرْسِيٍّ", "لَمْ يَرْكَبْ"], 0),
                ("Warum wollte er nicht nach vorn sitzen?", "لِمَاذَا لَمْ يَجْلِسْ إِلَى الأَمَامِ؟", ["Um seinen Schülern nicht den Rücken zuzukehren", "Weil der Esel zu schnell war", "Weil es dunkel war"], ["حَتَّى لَا يُعْطِيَ تَلَامِيذَهُ ظَهْرَهُ", "لِأَنَّ الحِمَارَ سَرِيعٌ", "لِأَنَّ الشَّارِعَ مُظْلِمٌ"], 0),
            ],
        ),
        (
            "تَعْلِيمُ الحِمَارِ القِرَاءَةَ",
            "Wie Nasreddin dem Esel das Lesen beibringen will",
            "donkey",
            [
                ("تَحَدَّى المَلِكُ جُحَا أَنْ يُعَلِّمَ حِمَارَهُ القِرَاءَةَ خِلَالَ عَشْرِ سَنَوَاتٍ.", "taḥaddā l-maliku dschuḥā an yuʿallima ḥimārahu l-qirāʾata khilāla ʿaschri sanawātin.", "Der König forderte Nasreddin heraus, seinem Esel innerhalb von zehn Jahren das Lesen beizubringen.", "يُعَلِّمَ"),
                ("وَافَقَ جُحَا وَقَالَ: سَأُعَلِّمُهُ القِرَاءَةَ، لَكِنْ أَحْتَاجُ إِلَى رَاتِبٍ شَهْرِيٍّ!", "wāfaqa dschuḥā wa-qāla: sa-uʿallimuhu l-qirāʾata, lākin aḥtādschu ilā rātibin schahriyyin!", "Nasreddin stimmte zu: Ich werde es ihm beibringen, aber ich brauche ein monatliches Gehalt!", "Zukunft سَأُعَلِّمُهُ"),
                ("قَالَ لَهُ صَدِيقُهُ بِخَوْفٍ: الحِمَارُ لَنْ يَتَعَلَّمَ القِرَاءَةَ أَبَدًا!", "qāla lahu ṣadīquhu bi-khaufin: al-ḥimāru lan yataʿallama l-qirāʾata abadan!", "Sein Freund warnte ihn erschrocken: Der Esel wird niemals lesen lernen!", "Zukunfts-Verneinung لَنْ"),
                ("ضَحِكَ جُحَا وَقَالَ: خِلَالَ عَشْرِ سَنَوَاتٍ إِمَّا يَمُوتُ الحِمَارُ أَوْ يَمُوتُ المَلِكُ أَوْ أَمُوتُ أَنَا!", "ḍaḥika dschuḥā wa-qāla: khilāla ʿaschri sanawātin immā yamūtu l-ḥimāru au yamūtu l-maliku au amūtu anā!", "Nasreddin lachte: In zehn Jahren stirbt entweder der Esel oder der König oder ich!", "Gegenwart يَمُوتُ / أَمُوتُ"),
            ],
            ("الوَقْتُ الطَّوِيلُ يَحُلُّ كَثِيرًا مِنَ التَّحَدِّيَاتِ.", "al-waqtu ṭ-ṭawīlu yaḥullu kathīran mina t-taḥaddiyāti.", "Zeit zu gewinnen ist oft die klügste Strategie."),
            ["القِرَاءَةَ", "سَنَوَاتٍ"],
            [
                ("Welche Verneinung bedeutet „wird niemals lernen“ (Zukunft)?", "اخْتَرْ نَفْيَ المُسْتَقْبَلِ:", "الحِمَارُ ______ يَتَعَلَّمَ القِرَاءَةَ.", ["لَنْ", "لَمْ", "لَيْسَ"], 0, "لَنْ verneint immer die Zukunft („wird nicht“).", "لَنْ تَنْفِي الفِعْلَ فِي المُسْتَقْبَلِ."),
                ("Wähle das Gegenwartsverb für أَنَا (ich brauche):", "اخْتَرِ المُضَارِعَ مَعَ (أَنَا):", "أَنَا ______ إِلَى وَقْتٍ طَوِيلٍ.", ["أَحْتَاجُ", "يَحْتَاجُ", "نَحْتَاجُ"], 0, "1. Person Singular Gegenwart beginnt immer mit أَ → أَحْتَاجُ.", "المُضَارِعُ مَعَ (أَنَا) يَبْدَأُ بِالهَمْزَةِ (أَ)."),
                ("Was bedeutet «سَأُعَلِّمُهُ»?", "مَا مَعْنَى «سَأُعَلِّمُهُ»؟", "اخْتَرْ:", ["Ich werde ihn lehren", "Ich habe ihn gelehrt", "Er lehrt mich"], 0, "سَـ (Zukunft) + أُعَلِّمُ (ich lehre) + ـهُ (ihn).", "سَـ لِلْمُسْتَقْبَلِ + أُعَلِّمُ (أنا)."),
            ],
            [
                ("Wie viel Zeit verlangte Nasreddin für das Experiment?", "كَمْ سَنَةً طَلَبَ جُحَا لِتَعْلِيمِ الحِمَارِ؟", ["Zehn Jahre", "Einen Tag", "Zwei Monate"], ["عَشْرَ سَنَوَاتٍ", "يَوْمًا وَاحِدًا", "شَهْرَيْنِ"], 0),
                ("Warum machte sich Nasreddin keine Sorgen?", "لِمَاذَا لَمْ يَقْلَقْ جُحَا؟", ["Weil in zehn Jahren vieles passieren kann", "Weil der Esel schon lesen konnte", "Weil der König es vergisst"], ["لِأَنَّ فِي عَشْرِ سَنَوَاتٍ قَدْ يَمُوتُ أَحَدُ الثَّلَاثَةِ", "لِأَنَّ الحِمَارَ يَقْرَأُ", "لِأَنَّ المَلِكَ يَنْسَى"], 0),
            ],
        ),
        (
            "رَائِحَةُ الشِّوَاءِ وَصَوْتُ النُّقُودِ",
            "Der Duft des Bratens und der Klang der Münzen",
            "coins_soup",
            [
                ("أَكَلَ فَقِيرٌ خُبْزًا جَافًّا قُرْبَ مَطْعَمٍ تَفُوحُ مِنْهُ رَائِحَةُ الشِّوَاءِ.", "akala faqīrun khubzan dschāffan qurba maṭʿamin tafūḥu minhu rāʾiḥatu sch-schiwāʾi.", "Ein armer Mann aß trockenes Brot neben einem Restaurant, aus dem Bratenduft strömte.", "Gegenwart تَفُوحُ"),
                ("غَضِبَ صَاحِبُ المَطْعَمِ وَقَالَ: لَمْ تَدْفَعْ ثَمَنَ الرَّائِحَةِ!", "ghaḍiba ṣāḥibu l-maṭʿami wa-qāla: lam tadfaʿ thamana r-rāʾiḥati!", "Der Wirt wurde wütend und schrie: Du hast den Preis für den Duft nicht bezahlt!", "Verneinung Vergangenheit لَمْ تَدْفَعْ"),
                ("أَخْرَجَ جُحَا كِيسَ نُقُودٍ وَهَزَّهُ قُرْبَ أُذُنِ التَّاجِرِ حَتَّى سَمِعَ الرَّنِينَ.", "akhradscha dschuḥā kīsa nuqūdin wa-hazzahu qurba udhuni t-tādschiri ḥattā samiʿa r-ranīna.", "Nasreddin holte einen Münzbeutel hervor und schüttelte ihn am Ohr des Wirts, bis es klimperte.", "Erzählung"),
                ("قَالَ جُحَا: لَا تَغْضَبْ! مَنْ يَبِيعُ رَائِحَةَ الطَّعَامِ يَقْبِضُ صَوْتَ النُّقُودِ!", "qāla dschuḥā: lā taghḍab! man yabīʿu rāʾiḥata ṭ-ṭaʿāmi yaqbiḍu ṣauta n-nuqūdi!", "Nasreddin sagte: Ärger dich nicht! Wer den Duft von Essen verkauft, bekommt den Klang von Münzen als Lohn!", "Verbot لَا تَغْضَبْ"),
            ],
            ("العَدْلُ الذَّكِيُّ يُعْطِي كُلَّ شَخْصٍ حَقَّهُ بِتَوَازُنٍ.", "al-ʿadlu dh-dhakiyyu yuʿṭī kulla schakhṣin ḥaqqahu bi-tawāzunin.", "Kluge Gerechtigkeit antwortet mit gleichem Maß."),
            ["الشِّوَاءِ", "النُّقُودِ"],
            [
                ("Wähle die richtige Verneinung für „du hast nicht bezahlt“:", "اخْتَرْ نَفْيَ المَاضِي:", "أَنْتَ ______ تَدْفَعْ الثَّمَنَ.", ["لَمْ", "لَنْ", "لَيْسَ"], 0, "لَمْ + Gegenwart (mit Sukun) verneint die Vergangenheit!", "لَمْ تَنْفِي المَاضِيَ مَعَ الفِعْلِ المُضَارِعِ."),
                ("Was bedeutet «لَا تَغْضَبْ!»?", "مَا مَعْنَى «لَا تَغْضَبْ!»؟", "اخْتَرْ:", ["Ärger dich nicht!", "Du hast dich nicht geärgert", "Er ärgert sich"], 0, "لَا + 2. Person (تَـ) mit Sukun bildet ein freundliches Verbot.", "لَا النَّاهِيَةُ لِلنَّهْيِ."),
                ("Wähle das Gegenwartsverb für «هُوَ» (er verkauft):", "اخْتَرِ المُضَارِعَ:", "التَّاجِرُ ______ الطَّعَامَ.", ["يَبِيعُ", "أَبِيعُ", "نَبِيعُ"], 0, "3. Person Singular maskulin Gegenwart beginnt mit يَـ → يَبِيعُ.", "يَاءُ المُضَارَعَةِ لِلْغَائِبِ."),
            ],
            [
                ("Wofür wollte der Restaurantbesitzer Geld verlangen?", "عَلَى مَاذَا طَلَبَ صَاحِبُ المَطْعَمِ النُّقُودَ؟", ["Für den Duft seines Bratens", "Für zwei Teller Suppe", "Für einen Stuhl"], ["عَلَى رَائِحَةِ الشِّوَاءِ", "عَلَى طَبَقَيْنِ مِنَ الحَسَاءِ", "عَلَى كُرْسِيٍّ"], 0),
                ("Wie bezahlte Nasreddin den Wirt?", "كَيْفَ دَفَعَ جُحَا لِصَاحِبِ المَطْعَمِ؟", ["Mit dem bloßen Klang klimpernder Münzen", "Mit zehn Goldstücken", "Mit Brot"], ["بِصَوْتِ رَنِينِ النُّقُودِ فَقَط", "بِعَشْرِ عُمُلَاتٍ ذَهَبِيَّةٍ", "بِالخُبْزِ"], 0),
            ],
        ),
        (
            "الغُصْنُ الَّذِي يَجْلِسُ عَلَيْهِ",
            "Der Ast, auf dem Nasreddin sitzt",
            "tree_branch",
            [
                ("يَجْلِسُ جُحَا فَوْقَ غُصْنٍ عَالٍ وَيَقْطَعُ الغُصْنَ نَفْسَهُ بِالمِنْشَارِ.", "yadschlisu dschuḥā fauqa ghuṣnin ʿālin wa-yaqṭaʿu l-ghuṣna nafsahu bi-l-minschāri.", "Nasreddin sitzt oben auf einem hohen Ast und sägt genau denselben Ast ab.", "Gegenwart يَجْلِسُ / يَقْطَعُ"),
                ("مَرَّ رَجُلٌ وَصَاحَ: لَا تَقْطَعِ الغُصْنَ! سَتَسْقُطُ عَلَى الأَرْضِ!", "marra radschulun wa-ṣāḥa: lā taqṭaʿi l-ghuṣna! sa-tasquṭu ʿalā l-arḍi!", "Ein Mann kam vorbei und rief: Säge den Ast nicht ab! Du wirst auf den Boden fallen!", "لَا تَقْطَعْ + Zukunft سَتَسْقُطُ"),
                ("لَمْ يَسْتَمِعْ جُحَا لِلنَّصِيحَةِ، وَبَعْدَ دَقِيقَةٍ انْكَسَرَ الغُصْنُ وَسَقَطَ!", "lam yastamiʿ dschuḥā li-n-naṣīḥati, wa-baʿda daqīqatin inkasara l-ghuṣnu wa-saqaṭa!", "Nasreddin hörte nicht auf den Rat, und nach einer Minute brach der Ast und er fiel herunter!", "لَمْ يَسْتَمِعْ"),
                ("قَامَ جُحَا وَرَكَضَ خَلْفَ الرَّجُلِ يَقُولُ: أَنْتَ تَعْلَمُ الغَيْبَ! أَخْبِرْنِي مَتَى سَأَتَزَوَّجُ أَوْ أُسَافِرُ!", "qāma dschuḥā wa-rakaḍa khalfa r-radschuli yaqūlu: anta taʿlamu l-ghayba! akhbirnī matā sa-atazawwadschu au usāfiru!", "Nasreddin stand auf und rannte dem Mann hinterher: Du kennst die Zukunft! Sag mir, wann ich reisen werde!", "Pointe!"),
            ],
            ("اسْتَمِعْ إِلَى النَّصِيحَةِ المَنْطِقِيَّةِ قَبْلَ فَوَاتِ الأَوَانِ.", "istamiʿ ilā n-naṣīḥati l-manṭiqiyyati qabla fawāti l-awāni.", "Höre auf vernünftigen Rat, bevor der Ast bricht."),
            ["الغُصْنَ", "لِلنَّصِيحَةِ"],
            [
                ("Was bedeutet «سَتَسْقُطُ»?", "مَا مَعْنَى «سَتَسْقُطُ»؟", "اخْتَرْ:", ["Du wirst fallen", "Du bist gefallen", "Ich falle nicht"], 0, "سَـ (Zukunft) + تَسْقُطُ (du fällst) = „Du wirst fallen“.", "سَـ لِلْمُسْتَقْبَلِ + تَـ لِلْمُخَاطَبِ."),
                ("Verneine die Vergangenheit: „Nasreddin hörte nicht zu“:", "انْفِ المَاضِيَ:", "______ يَسْتَمِعْ جُحَا لِلنَّصِيحَةِ.", ["لَمْ", "لَا", "لَيْسَ"], 0, "لَمْ + Gegenwartsform verneint eine Handlung in der Vergangenheit.", "لَمْ تَنْفِي الفِعْلَ فِي المَاضِي."),
                ("Wähle das Verb für «نَحْنُ» (wir sitzen):", "اخْتَرْ مَعَ (نَحْنُ):", "نَحْنُ ______ تَحْتَ الشَّجَرَةِ.", ["نَجْلِسُ", "يَجْلِسُ", "أَجْلِسُ"], 0, "نَحْنُ (wir) beginnt im Präsens immer mit نَـ → نَجْلِسُ.", "نُونُ المُضَارَعَةِ لِـ(نَحْنُ)."),
            ],
            [
                ("Wovor warnte der Passant Nasreddin?", "مِمَّ حَذَّرَ الرَّجُلُ جُحَا؟", ["Dass er mit dem abgesägten Ast herunterfallen wird", "Dass es bald regnet", "Dass sein Esel wegläuft"], ["أَنَّهُ سَيَسْقُطُ مَعَ الغُصْنِ", "أَنَّ المَطَرَ سَيَنْزِلُ", "أَنَّ الحِمَارَ سَيَهْرُبُ"], 0),
                ("Warum rannte Nasreddin dem Mann nach dem Sturz hinterher?", "لِمَاذَا رَكَضَ جُحَا خَلْفَ الرَّجُلِ؟", ["Er hielt ihn für einen Hellseher, der die Zukunft kennt", "Er wollte die Säge zurück", "Er wollte ihm Äpfel geben"], ["ظَنَّ أَنَّهُ يَعْلَمُ المُسْتَقْبَلَ", "أَرَادَ المِنْشَارَ", "أَرَادَ إِعْطَاءَهُ تُفَّاحًا"], 0),
            ],
        ),
        (
            "جُحَا وَالمَطَرُ الغَزِيرُ",
            "Nasreddin rennt im starken Regen",
            "lantern",
            [
                ("يَنْزِلُ المَطَرُ الغَزِيرُ فِي الشَّارِعِ وَالنَّاسُ يَرْكُضُونَ إِلَى بُيُوتِهِمْ.", "yanzilu l-maṭaru l-ghazīru fī sch-schāriʿi wa-n-nāsu yarkuḍūna ilā buyūtihim.", "Starker Regen fällt auf die Straße und die Leute rennen in ihre Häuser.", "يَنْزِلُ / يَرْكُضُونَ"),
                ("رَأَى جُحَا جَارَهُ يَرْكُضُ بِسُرْعَةٍ فَقَالَ: لِمَاذَا تَهْرُبُ مِنْ مَطَرِ اللَّهِ؟ هَذَا لَيْسَ جَمِيلًا!", "raʾā dschuḥā dschārahu yarkuḍu bi-surʿatin fa-qāla: li-mādhā tahrubu min maṭari llāhi? hādhā laysa dschamīlan!", "Nasreddin sah seinen Nachbarn rennen und sagte: Warum läufst du vor Gottes Regen weg? Das ist nicht schön!", "لَيْسَ جَمِيلًا"),
                ("فِي اليَوْمِ التَّالِي نَزَلَ المَطَرُ مَرَّةً أُخْرَى، فَرَأَى الجَارُ جُحَا نَفْسَهُ يَرْكُضُ بِكُلِّ قُوَّتِهِ!", "fī l-yaumi t-tālī nazala l-maṭaru marratan ukhrā, fa-raʾā l-dschāru dschuḥā nafsahu yarkuḍu bi-kulli quwwatihi!", "Am nächsten Tag regnete es wieder, und der Nachbar sah Nasreddin selbst aus voller Kraft rennen!", "يَرْكُضُ"),
                ("قَالَ جُحَا وَهُوَ يَلْهَثُ: أَنَا لَا أَهْرُبُ مِنَ المَطَرِ، أَنَا أَرْكُضُ حَتَّى لَا أَدُوسَ عَلَى رَحْمَةِ اللَّهِ!", "qāla dschuḥā wa-huwa yalhathu: anā lā ahrubu mina l-maṭari, anā arkuḍu ḥattā lā adūsa ʿalā raḥmati llāhi!", "Nasreddin keuchte: Ich laufe nicht vor dem Regen weg – ich renne, damit ich nicht auf Gottes Segen trete!", "لَا أَهْرُبُ / لَا أَدُوسَ"),
            ],
            ("قَبْلَ أَنْ تَنْتَقِدَ الآخَرِينَ تَذَكَّرْ أَنَّكَ قَدْ تَمُرُّ بِنَفْسِ المَوْقِفِ.", "qabla an tantaqida l-ākharīna tadhakkar annaka qad tamurru bi-nafsi l-mauqifi.", "Bevor du andere kritisierst, denk daran: Morgen steckst du vielleicht selbst im selben Regen."),
            ["المَطَرُ", "أَهْرُبُ"],
            [
                ("Wähle die richtige Gegenwartsform für أَنَا (ich renne):", "اخْتَرِ الصَّحِيحَ:", "أَنَا ______ بِسُرْعَةٍ.", ["أَرْكُضُ", "يَرْكُضُ", "تَرْكُضُ"], 0, "Für أَنَا beginnt das Gegenwartsverb mit أَ → أَرْكُضُ.", "أَلِفُ المُضَارَعَةِ لِـ(أَنَا)."),
                ("Wie verneint man «أَنَا أَهْرُبُ» (Gegenwart)?", "انْفِ الجُمْلَةَ فِي الحَاضِرِ:", "أَنَا ______ أَهْرُبُ مِنَ المَطَرِ.", ["لَا", "لَمْ", "لَيْسَ"], 0, "لَا verneint Handlungen in der Gegenwart.", "لَا تَنْفِي المُضَارِعَ."),
                ("Was bedeutet «هَذَا لَيْسَ صَعْبًا»?", "مَا مَعْنَى «هَذَا لَيْسَ صَعْبًا»؟", "اخْتَرْ:", ["Das ist nicht schwer", "Das war schwer", "Das wird schwer"], 0, "لَيْسَ verneint den Nominalsatz („ist nicht“).", "لَيْسَ لِنَفْيِ الجُمْلَةِ الاسْمِيَّةِ."),
            ],
            [
                ("Was warf Nasreddin dem Nachbarn am ersten Tag vor?", "مَاذَا قَالَ جُحَا لِلْجَارِ فِي اليَوْمِ الأَوَّلِ؟", ["Warum er vor dem Regen wegrennt", "Warum er keinen Schirm hat", "Warum er so langsam geht"], ["لِمَاذَا يَهْرُبُ مِنَ المَطَرِ", "لِمَاذَا لَا يَحْمِلُ مِظَلَّةً", "لِمَاذَا يَمْشِي بِبُطْءٍ"], 0),
                ("Welche witzige Ausrede hatte Nasreddin am zweiten Tag?", "مَا عُذْرُ جُحَا الطَّرِيفُ فِي اليَوْمِ الثَّانِي؟", ["Er renne, um nicht auf den Regen zu treten", "Er trainiere für ein Rennen", "Er suche seinen Schlüssel"], ["يَرْكُضُ حَتَّى لَا يَدُوسَ عَلَى المَطَرِ", "يَتَدَرَّبُ لِلسِّبَاقِ", "يَبْحَثُ عَنِ المِفْتَاحِ"], 0),
            ],
        ),
    ],
    "unit4_prep_idafa": [
        (
            "كُلْ يَا مِعْطَفِي الجَمِيلَ!",
            "„Iss, mein schöner Mantel!“",
            "coat_feast",
            [
                ("دُعِيَ جُحَا إِلَى وَلِيمَةٍ كَبِيرَةٍ، فَذَهَبَ بِثِيَابِهِ القَدِيمَةِ فَلَمْ يَهْتَمَّ بِهِ أَحَدٌ.", "duʿiya dschuḥā ilā walīmatin kabīratin, fa-dhahaba bi-thiyābihi l-qadīmati fa-lam yahtamma bihi aḥadun.", "Nasreddin wurde zu einem großen Festmahl eingeladen; er ging in alter Kleidung und niemand beachtete ihn.", "Präposition بِـ + Possessiv ـهِ"),
                ("عَادَ إِلَى بَيْتِهِ وَارْتَدَى مِعْطَفَهُ الفَاخِرَ، فَرَحَّبَ بِهِ صَاحِبُ البَيْتِ بِحَرَارَةٍ.", "ʿāda ilā baytihi wa-rtadā miʿṭafahu l-fākhira, fa-raḥḥaba bihi ṣāḥibu l-bayti bi-ḥarāratin.", "Er kehrte nach Hause zurück, zog seinen prächtigen Mantel an, und der Hausherr begrüßte ihn herzlich.", "Idafa صَاحِبُ البَيْتِ"),
                ("وُضِعَ الطَّعَامُ عَلَى المَائِدَةِ، فَأَمْسَكَ جُحَا طَرَفَ مِعْطَفِهِ وَغَمَسَهُ فِي الطَّبَقِ!", "wuḍiʿa ṭ-ṭaʿāmu ʿalā l-māʾidati, fa-amsaka dschuḥā ṭarafa miʿṭafihi wa-ghamasahu fī ṭ-ṭabaqi!", "Das Essen wurde auf den Tisch gestellt; da nahm Nasreddin den Zipfel seines Mantels und tunkte ihn in den Teller!", "عَلَى المَائِدَةِ / فِي الطَّبَقِ"),
                ("قَالَ جُحَا لِلحَاضِرِينَ: كُلْ يَا مِعْطَفِي! فَالدَّعْوَةُ وَالاحْتِرَامُ لَكَ أَنْتَ وَلَيْسَ لِي!", "qāla dschuḥā li-l-ḥāḍirīna: kul yā miʿṭafī! fa-d-daʿwatu wa-l-iḥtirāmu laka anta wa-laysa lī!", "Nasreddin sagte zu den Gästen: Iss, mein Mantel! Denn die Einladung und der Respekt galten dir, nicht mir!", "Possessiv مِعْطَفِي / لَكَ / لِي"),
            ],
            ("قِيمَةُ الإِنْسَانِ بِأَخْلَاقِهِ وَعِلْمِهِ لَا بِمَلَابِسِهِ.", "qīmatu l-insāni bi-akhlāqihi wa-ʿilmihi lā bi-malābisihi.", "Der Wert eines Menschen liegt in seinem Charakter, nicht in seinem Mantel."),
            ["مِعْطَفَهُ", "المَائِدَةِ"],
            [
                ("Wie heißt „mein Mantel“ mit Possessiv-Endung?", "كَيْفَ نَقُولُ «معطفي»؟", "مِعْطَف + (أَنَا) =", ["مِعْطَفِي", "مِعْطَفُكَ", "مِعْطَفُهُ"], 0, "Die Endung ـي bedeutet „mein“ → مِعْطَفِي.", "يَاءُ المُتَكَلِّمِ لِلْمِلْكِيَّةِ (أَنَا)."),
                ("Wähle die richtige Idafa für „der Besitzer des Hauses“:", "اخْتَرِ الإِضَافَةَ الصَّحِيحَةَ:", "„Hausherr“ =", ["صَاحِبُ البَيْتِ", "الصَّاحِبُ البَيْتِ", "صَاحِبُ بَيْتٌ"], 0, "Bei der Idafa hat das 1. Wort NIE الـ, das 2. Wort hat الـ und Kasra ـِ.", "المُضَافُ بِلَا (الـ) وَالمُضَافُ إِلَيْهِ مَجْرُورٌ."),
                ("Welcher Vokal steht nach «عَلَى» (auf)?", "مَا حَرَكَةُ آخِرِ الاسْمِ بَعْدَ «عَلَى»؟", "الطَّعَامُ عَلَى ______.", ["المَائِدَةِ", "المَائِدَةُ", "المَائِدَةَ"], 0, "Nach Präpositionen (فِي، عَلَى، مِنْ، إِلَى) steht immer der Genitiv mit Kasra (ـِ).", "الاسْمُ بَعْدَ حَرْفِ الجَرِّ مَجْرُورٌ بِالكَسْرَةِ."),
            ],
            [
                ("Warum wurde Nasreddin beim zweiten Besuch plötzlich herzlich begrüßt?", "لِمَاذَا رَحَّبُوا بِجُحَا فِي المَرَّةِ الثَّانِيَةِ؟", ["Weil er einen prächtigen Mantel trug", "Weil er Geld mitbrachte", "Weil er Musik spielte"], ["لِأَنَّهُ ارْتَدَى مِعْطَفًا فَاخِرًا", "لِأَنَّهُ أَحْضَرَ نُقُودًا", "لِأَنَّهُ عَزَفَ مُوسِيقَى"], 0),
                ("Was sagte Nasreddin zu seinem Mantel?", "مَاذَا قَالَ جُحَا لِمِعْطَفِهِ؟", ["Iss, mein Mantel, denn die Einladung galt dir!", "Du bist zu warm!", "Ich wasche dich morgen!"], ["كُلْ يَا مِعْطَفِي فَالاحْتِرَامُ لَكَ!", "أَنْتَ دَافِئٌ جِدًّا!", "سَأَغْسِلُكَ غَدًا!"], 0),
            ],
        ),
        (
            "الحَبْلُ وَتَجْفِيفُ الدَّقِيقِ",
            "Das Seil zum Mehl-Trocknen",
            "pot",
            [
                ("جَاءَ جَارُ جُحَا إِلَى بَابِ الدَّارِ وَطَلَبَ حَبْلَ الغَسِيلِ.", "dschāʾa dschāru dschuḥā ilā bābi d-dāri wa-ṭalaba ḥabla l-ghasīli.", "Nasreddins Nachbar kam zur Haustür und bat um die Wäscheleine.", "Idafa بَابِ الدَّارِ / حَبْلَ الغَسِيلِ"),
                ("دَخَلَ جُحَا إِلَى البَيْتِ ثُمَّ عَادَ وَقَالَ: آسِفٌ، زَوْجَتِي تَنْشُرُ الدَّقِيقَ عَلَى الحَبْلِ!", "dakhala dschuḥā ilā l-bayti thumma ʿāda wa-qāla: āsifun, zaudschatī tanschuru d-daqīqa ʿalā l-ḥabli!", "Nasreddin ging ins Haus, kam zurück und sagte: Tut mir leid, meine Frau hängt gerade Mehl auf dem Seil zum Trocknen auf!", "زَوْجَتِي / عَلَى الحَبْلِ"),
                ("ضَحِكَ الجَارُ وَقَالَ: كَيْفَ يُنْشَرُ الدَّقِيقُ عَلَى حَبْلٍ يَا جُحَا؟", "ḍaḥika l-dschāru wa-qāla: kayfa yunscharu d-daqīqu ʿalā ḥablin yā dschuḥā?", "Der Nachbar lachte: Wie hängt man denn Mehl auf ein Seil, Nasreddin?", "عَلَى حَبْلٍ"),
                ("أَجَابَ جُحَا بِهُدُوءٍ: عِنْدَمَا لَا أُرِيدُ إِعَارَةَ حَبْلِي، فَيُمْكِنُ نَشْرُ الدَّقِيقِ عَلَيْهِ بِنَجَاحٍ!", "adschāba dschuḥā bi-hudūʾin: ʿindamā lā urīdu iʿārata ḥablī, fa-yumkinu naschru d-daqīqi ʿalayhi bi-nadschāḥin!", "Nasreddin erwiderte ruhig: Wenn ich mein Seil nicht verleihen will, lässt sich sogar Mehl wunderbar darauf trocknen!", "حَبْلِي / بِهُدُوءٍ"),
            ],
            ("الصَّرَاحَةُ البَسِيطَةُ أَفْضَلُ مِنَ الأَعْذَارِ الغَرِيبَةِ.", "aṣ-ṣarāḥatu l-basīṭatu afḍalu mina l-aʿdhāri l-gharībati.", "Ein ehrliches Nein ist besser als eine abenteuerliche Ausrede."),
            ["الدَّقِيقَ", "حَبْلِي"],
            [
                ("Was bedeutet «بَابُ الدَّارِ»?", "مَا مَعْنَى «بَابُ الدَّارِ»؟", "تَرْجِمِ الإِضَافَةَ:", ["Die Tür des Hauses", "Die Tür ist offen", "Ein großes Haus"], 0, "Idafa: بَابُ (Tür, ohne الـ) + الدَّارِ (des Hauses).", "تَرْكِيبُ إِضَافَةٍ."),
                ("Wähle „seine Frau“ (زَوْجَة + هُوَ):", "اخْتَرْ «زوجته»:", "زَوْجَة + (هُوَ) =", ["زَوْجَتُهُ", "زَوْجَتِي", "زَوْجَتُهَا"], 0, "ـهُ bedeutet „sein“, und ة wird vor der Endung zu ت → زَوْجَتُهُ.", "التَّاءُ المَرْبُوطَةُ تَصِيرُ مَفْتُوحَةً قَبْلَ الضَّمِيرِ."),
                ("Ergänze die Präposition: „Er antwortete mit Ruhe“:", "اخْتَرْ حَرْفَ الجَرِّ:", "أَجَابَ جُحَا ______.", ["بِهُدُوءٍ", "عَلَى هُدُوءٍ", "مِنْ هُدُوءٍ"], 0, "بِـ bedeutet „mit“ (Art und Weise) → بِهُدُوءٍ.", "حَرْفُ البَاءِ يُفِيدُ الحَالَ أَوِ الوَسِيلَةَ."),
            ],
            [
                ("Was wollte der Nachbar von Nasreddin ausleihen?", "مَاذَا أَرَادَ الجَارُ أَنْ يَسْتَعِيرَ؟", ["Die Wäscheleine", "Einen Kochtopf", "Einen Stift"], ["حَبْلَ الغَسِيلِ", "قِدْرًا", "قَلَمًا"], 0),
                ("Welche lustige Ausrede erfand Nasreddin?", "مَا العُذْرُ الَّذِي اخْتَرَعَهُ جُحَا؟", ["Seine Frau trockne gerade Mehl auf dem Seil", "Das Seil sei im Meer", "Der Esel habe es gegessen"], ["زَوْجَتُهُ تَنْشُرُ الدَّقِيقَ عَلَى الحَبْلِ", "الحَبْلُ فِي البَحْرِ", "أَكَلَهُ الحِمَارُ"], 0),
            ],
        ),
        (
            "العَشَرَةُ حَمِيرٍ",
            "Nasreddin zählt seine zehn Esel",
            "donkey",
            [
                ("اشْتَرَى جُحَا عَشَرَةَ حَمِيرٍ مِنَ السُّوقِ وَرَكِبَ وَاحِدًا مِنْهَا.", "ischtarā dschuḥā ʿascharata ḥamīrin mina s-sūqi wa-rakiba wāḥidan minhā.", "Nasreddin kaufte zehn Esel auf dem Markt und setzte sich auf einen davon.", "مِنَ السُّوقِ / مِنْهَا"),
                ("فِي الطَّرِيقِ عَدَّ حَمِيرَهُ أَمَامَهُ فَوَجَدَهَا تِسْعَةً فَقَط!", "fī ṭ-ṭarīqi ʿadda ḥamīrahu amāmahu fa-wadschadahā tisʿatan faqaṭ!", "Unterwegs zählte er die Esel vor sich und kam nur auf neun!", "فِي الطَّرِيقِ / حَمِيرَهُ"),
                ("نَزَلَ جُحَا عَنْ ظَهْرِ الحِمَارِ وَعَدَّهَا مَرَّةً أُخْرَى، فَوَجَدَهَا عَشَرَةً كَامِلَةً!", "nazala dschuḥā ʿan ẓahri l-ḥimāri wa-ʿaddahā marratan ukhrā, fa-wadschadahā ʿascharatan kāmilatan!", "Nasreddin stieg vom Rücken des Esels ab, zählte noch einmal – und es waren volle zehn!", "عَنْ ظَهْرِ الحِمَارِ"),
                ("فَقَرَّرَ جُحَا أَنْ يَمْشِيَ عَلَى قَدَمَيْهِ وَقَالَ: المَشْيُ خَيْرٌ مِنْ خَسَارَةِ حِمَارٍ كَامِلٍ!", "fa-qarrara dschuḥā an yamschiya ʿalā qadamayhi wa-qāla: al-maschyu khayrun min khasārati ḥimārin kāmilin!", "Da beschloss Nasreddin zu Fuß zu gehen und sagte: Lieber laufen, als einen ganzen Esel verlieren!", "عَلَى قَدَمَيْهِ / مِنْ خَسَارَةِ"),
            ],
            ("لَا تَنْسَ نَفْسَكَ أَوْ مَا تَجْلِسُ عَلَيْهِ عِنْدَمَا تَحْسُبُ نِعَمَكَ!", "lā tansa nafsaka au mā tadschlisu ʿalayhi ʿindamā taḥsubu niʿamaka!", "Vergiss beim Zählen nicht genau das, worauf du selbst gerade sitzt!"),
            ["تِسْعَةً", "حِمَارٍ"],
            [
                ("Was bedeutet «مِنْهَا»?", "مَا مَعْنَى «مِنْهَا»؟", "اخْتَرْ:", ["Davon / von ihnen", "Auf mir", "Mit dir"], 0, "مِنْ (von) + ـهَا (ihr/ihnen bei Sachplural wie حَمِير) = „davon“.", "جَمْعُ غَيْرِ العَاقِلِ يُعَامَلُ مُعَامَلَةَ المُفْرَدِ المُؤَنَّثِ (ـهَا)."),
                ("Ergänze die Idafa „der Rücken des Esels“:", "أَكْمِلِ الإِضَافَةَ:", "نَزَلَ جُحَا عَنْ ______.", ["ظَهْرِ الحِمَارِ", "الظَّهْرِ الحِمَارِ", "ظَهْرٌ الحِمَارُ"], 0, "ظَهْرِ ohne الـ + الحِمَارِ mit الـ und Kasra.", "مُضَافٌ نَكِرَةٌ + مُضَافٌ إِلَيْهِ مَعْرِفَةٌ."),
                ("Wähle die richtige Endung nach «فِي»:", "اخْتَرِ الضَّبْطَ الصَّحِيحَ:", "عَدَّ الحَمِيرَ فِي ______.", ["الطَّرِيقِ", "الطَّرِيقُ", "الطَّرِيقَ"], 0, "Nach فِي steht immer der Genitiv auf ـِ → الطَّرِيقِ.", "مَجْرُورٌ بِـ(فِي) وَعَلَامَةُ جَرِّهِ الكَسْرَةُ."),
            ],
            [
                ("Warum zählte Nasreddin beim Reiten nur neun Esel?", "لِمَاذَا وَجَدَ جُحَا تِسْعَةَ حَمِيرٍ فَقَط عِنْدَمَا رَكِبَ؟", ["Er vergaß den Esel mitzuzählen, auf dem er saß", "Ein Esel lief weg", "Er kaufte nur neun"], ["نَسِيَ أَنْ يَعُدَّ الحِمَارَ الَّذِي يَرْكَبُهُ", "هَرَبَ حِمَارٌ", "اشْتَرَى تِسْعَةً فَقَط"], 0),
                ("Was beschloss Nasreddin am Ende?", "مَاذَا قَرَّرَ جُحَا فِي النِّهَايَةِ؟", ["Lieber zu Fuß zu gehen", "Die Esel zu verkaufen", "Zu schlafen"], ["أَنْ يَمْشِيَ عَلَى قَدَمَيْهِ", "أَنْ يَبِيعَ الحَمِيرَ", "أَنْ يَنَامَ"], 0),
            ],
        ),
        (
            "الرِّسَالَةُ السِّرِّيَّةُ",
            "Der geheimnisvolle Brief an sich selbst",
            "court_judge",
            [
                ("رَأَى صَدِيقٌ جُحَا يَكْتُبُ رِسَالَةً طَوِيلَةً بِالقَلَمِ عَلَى وَرَقَةٍ.", "raʾā ṣadīqun dschuḥā yaktubu risālatan ṭawīlatan bi-l-qalami ʿalā waraqatin.", "Ein Freund sah Nasreddin einen langen Brief mit dem Stift auf ein Blatt schreiben.", "بِالقَلَمِ / عَلَى وَرَقَةٍ"),
                ("سَأَلَهُ الصَّدِيقُ: إِلَى مَنْ تَكْتُبُ هَذِهِ الرِّسَالَةَ يَا جُحَا؟", "saʾalahu ṣ-ṣadīqu: ilā man taktubu hādhihi r-risālata yā dschuḥā?", "Der Freund fragte ihn: An wen schreibst du diesen Brief, Nasreddin?", "إِلَى مَنْ"),
                ("قَالَ جُحَا: أَكْتُبُهَا إِلَى نَفْسِي!", "qāla dschuḥā: aktubuhā ilā nafsī!", "Nasreddin sagte: Ich schreibe ihn an mich selbst!", "إِلَى نَفْسِي"),
                ("تَعَجَّبَ الصَّدِيقُ وَسَأَلَ: وَمَاذَا فِيهَا؟ فَأَجَابَ جُحَا: كَيْفَ أَعْرِفُ وَهِيَ لَمْ تَصِلْنِي بَعْدُ!", "taʿaddschaba ṣ-ṣadīqu wa-saʾala: wa-mādhā fīhā? fa-adschāba dschuḥā: kayfa aʿrifu wa-hiya lam taṣilnī baʿdu!", "Der Freund staunte: Und was steht darin? Nasreddin erwiderte: Woher soll ich das wissen – er ist ja noch gar nicht angekommen!", "فِيهَا + Pointe"),
            ],
            ("قَلِيلٌ مِنَ الفُكَاهَةِ يَجْعَلُ التَّعَلُّمَ أَسْهَلَ وَأَمْتَعَ.", "qalīlun mina l-fukāhati yadschʿalu t-taʿalluma ashala wa-amtaʿa.", "Ein bisschen Humor macht das Lernen leichter und fröhlicher."),
            ["رِسَالَةً", "نَفْسِي"],
            [
                ("Was bedeutet «فِيهَا»?", "مَا مَعْنَى «فِيهَا»؟", "اخْتَرْ:", ["Darin (in ihr)", "Mit mir", "Zu dir"], 0, "فِي (in) + ـهَا (sie, bezogen auf الرِّسَالَة weiblich) = „darin“.", "فِي + الضَّمِير (هَا) يَعُودُ عَلَى الرِّسَالَةِ."),
                ("Wähle „mit dem Stift“:", "اخْتَرْ «بالقلم»:", "يَكْتُبُ جُحَا ______.", ["بِالقَلَمِ", "عَلَى القَلَمِ", "مِنَ القَلَمِ"], 0, "بِـ zeigt das Werkzeug („mit dem Stift“).", "البَاءُ لِلِاسْتِعَانَةِ."),
                ("Wie heißt „dein Freund“ (صَدِيق + أَنْتَ)?", "كَيْفَ نَقُولُ «صديقك»؟", "صَدِيق + (أَنْتَ) =", ["صَدِيقُكَ", "صَدِيقِي", "صَدِيقُنَا"], 0, "ـكَ ist das Possessivsuffix für „dein“ (m.).", "الكَافُ لِلْمُخَاطَبِ (أَنْتَ)."),
            ],
            [
                ("An wen schrieb Nasreddin den Brief?", "إِلَى مَنْ كَتَبَ جُحَا الرِّسَالَةَ؟", ["An sich selbst", "An den König", "An seinen Nachbarn"], ["إِلَى نَفْسِهِ", "إِلَى المَلِكِ", "إِلَى جَارِهِ"], 0),
                ("Warum wollte Nasreddin nicht verraten, was im Brief steht?", "لِمَاذَا قَالَ جُحَا إِنَّهُ لَا يَعْرِفُ مَا فِي الرِّسَالَةِ؟", ["Weil der Brief noch nicht bei ihm angekommen sei", "Weil er seine Brille verlor", "Weil das Papier leer war"], ["لِأَنَّ الرِّسَالَةَ لَمْ تَصِلْهُ بَعْدُ", "لِأَنَّهُ فَقَدَ نَظَّارَتَهُ", "لِأَنَّ الوَرَقَةَ فَارِغَةٌ"], 0),
            ],
        ),
        (
            "ضَيْفٌ بِغَيْرِ دَعْوَةٍ",
            "Der ungebetene Gast am Tisch",
            "coat_feast",
            [
                ("جَلَسَ جُحَا مَعَ أُسْرَتِهِ حَوْلَ طَاوِلَةِ العَشَاءِ، فَدَخَلَ رَجُلٌ فُضُولِيٌّ بِلَا دَعْوَةٍ.", "dschalasa dschuḥā maʿa usratihi ḥaula ṭāwilati l-ʿaschāʾi, fa-dakhala radschulun fuḍūliyyun bi-lā daʿwatin.", "Nasreddin saß mit seiner Familie am Abendtisch, da kam ein neugieriger Mann ohne Einladung herein.", "Idafa طَاوِلَةِ العَشَاءِ"),
                ("بَدَأَ الرَّجُلُ يَأْكُلُ بِسُرْعَةٍ مِنْ طَبَقِ جُحَا وَسَأَلَ: أَخْبِرْنِي يَا جُحَا، مَا أَجْمَلُ شَيْءٍ فِي بَيْتِكَ؟", "badaʾa r-radschulu yaʾkulu bi-surʿatin min ṭabaqi dschuḥā wa-saʾala: akhbirnī yā dschuḥā, mā adschmalu schayʾin fī baytika?", "Der Mann aß hastig von Nasreddins Teller und fragte: Sag mal, Nasreddin, was ist das Schönste in deinem Haus?", "بَيْتِكَ / طَبَقِ جُحَا"),
                ("نَظَرَ جُحَا إِلَى البَابِ المَفْتُوحِ وَقَالَ: بَابُ الخُرُوجِ يَا صَدِيقِي!", "naẓara dschuḥā ilā l-bābi l-maftūḥi wa-qāla: bābu l-khurūdschi yā ṣadīqī!", "Nasreddin schaute zur offenen Tür und sagte: Die Ausgangstür, mein Freund!", "Idafa بَابُ الخُرُوجِ"),
                ("فَهِمَ الضَّيْفُ الإِشَارَةَ، فَشَكَرَ جُحَا عَلَى العَشَاءِ وَخَرَجَ مُبْتَسِمًا!", "fahima ḍ-ḍayfu l-ischārata, fa-schakara dschuḥā ʿalā l-ʿaschāʾi wa-kharadscha mubtasiman!", "Der Gast verstand den Wink, dankte Nasreddin für das Abendessen und ging lächelnd hinaus!", "عَلَى العَشَاءِ"),
            ],
            ("الإِشَارَةُ اللَّطِيفَةُ تَكْفِي اللَّبِيبَ لِلفَهْمِ.", "al-ischāratu l-laṭīfatu takfī l-labība li-l-fahmi.", "Ein freundlicher Wink reicht einem klugen Menschen."),
            ["العَشَاءِ", "الخُرُوجِ"],
            [
                ("Wähle die richtige Idafa für „der Abendtisch“:", "اخْتَرِ الإِضَافَةَ الصَّحِيحَةَ:", "جَلَسُوا حَوْلَ ______.", ["طَاوِلَةِ العَشَاءِ", "الطَّاوِلَةِ العَشَاءِ", "طَاوِلَةٌ العَشَاءُ"], 0, "طَاوِلَةِ (ohne الـ) + العَشَاءِ (mit الـ und Kasra).", "المُضَافُ بِلَا (الـ)."),
                ("Wie heißt „unsere Familie“ (أُسْرَة + نَحْنُ)?", "اخْتَرْ «أسرتنا»:", "أُسْرَة + (نَحْنُ) =", ["أُسْرَتُنَا", "أُسْرَتُهُ", "أُسْرَتِي"], 0, "ـنَا bedeutet „unser“ → أُسْرَتُنَا.", "ـنَا لِلْمُتَكَلِّمِينَ (نَحْنُ)."),
                ("Wähle die passende Präposition nach «نَظَرَ» (blickte zu):", "اخْتَرْ حَرْفَ الجَرِّ:", "نَظَرَ جُحَا ______ البَابِ.", ["إِلَى", "بِـ", "عَنْ"], 0, "نَظَرَ steht im Arabischen fest mit إِلَى (auf/zu etwas blicken).", "الفِعْلُ (نَظَرَ) يَتَعَدَّى بِحَرْفِ الجَرِّ (إِلَى)."),
            ],
            [
                ("Was tat der ungebetene Mann sofort?", "مَاذَا فَعَلَ الرَّجُلُ فَوْرًا؟", ["Er aß hastig von Nasreddins Teller", "Er kochte Suppe", "Er reparierte die Tür"], ["أَكَلَ بِسُرْعَةٍ مِنْ طَبَقِ جُحَا", "طَبَخَ الحَسَاءَ", "أَصْلَحَ البَابَ"], 0),
                ("Was bezeichnete Nasreddin als das Schönste in seinem Haus?", "مَا أَجْمَلُ شَيْءٍ فِي بَيْتِ جُحَا كَمَا قَالَ؟", ["Die Ausgangstür", "Den großen Teppich", "Das Fenster"], ["بَابُ الخُرُوجِ", "السَّجَّادَةُ الكَبِيرَةُ", "النَّافِذَةُ"], 0),
            ],
        ),
    ],
    "unit5_plural_q": [
        (
            "كَمْ نَجْمَةً فِي السَّمَاءِ؟",
            "Wie viele Sterne sind am Himmel?",
            "stars_sky",
            [
                ("سَأَلَ رَجُلٌ مَغْرُورٌ جُحَا أَمَامَ النَّاسِ: كَمْ نَجْمَةً فِي السَّمَاءِ؟", "saʾala radschulun maghrūrun dschuḥā amāma n-nāsi: kam nadschmatan fī s-samāʾi?", "Ein eingebildeter Mann fragte Nasreddin vor allen Leuten: Wie viele Sterne sind am Himmel?", "كَمْ + Singular نَجْمَةً"),
                ("أَجَابَ جُحَا فَوْرًا: عَدَدُ النُّجُومِ بِقَدْرِ شَعَرَاتِ ذَيْلِ حِمَارِي!", "adschāba dschuḥā fauran: ʿadadu n-nudschūmi bi-qadri schaʿarāti dhayli ḥimārī!", "Nasreddin antwortete sofort: Genau so viele Sterne, wie Haare am Schwanz meines Esels sind!", "Plural النُّجُوم / شَعَرَات"),
                ("ضَحِكَ الرَّجُلُ وَقَالَ: كَيْفَ تَعْرِفُ ذَلِكَ؟ وَكَمْ شَعْرَةً فِي ذَيْلِ حِمَارِكَ؟", "ḍaḥika r-radschulu wa-qāla: kayfa taʿrifu dhālika? wa-kam schaʿratan fī dhayli ḥimārika?", "Der Mann lachte: Woher willst du das wissen? Und wie viele Haare hat der Schwanz deines Esels?", "كَيْفَ / كَمْ"),
                ("قَالَ جُحَا بِثِقَةٍ: إِذَا كُنْتَ لَا تُصَدِّقُنِي فَعُدَّ النُّجُومَ أَوَّلًا ثُمَّ عُدَّ شَعَرَاتِ الحِمَارِ!", "qāla dschuḥā bi-thiqatin: idhā kunta lā tuṣaddiqunī fa-ʿudda n-nudschūma awwalan thumma ʿudda schaʿarāti l-ḥimāri!", "Nasreddin sagte selbstsicher: Wenn du mir nicht glaubst, zähl erst die Sterne und dann die Haare des Esels!", "Pointe!"),
            ],
            ("السُّؤَالُ التَّعْجِيزِيُّ يَسْتَحِقُّ جَوَابًا ذَكِيًّا وَطَرِيفًا.", "as-suʾālu t-taʿdschīziyyu yastaḥiqqu dschawāban dhakiyyan wa-ṭarīfan.", "Auf eine unmögliche Fangfrage gehört eine ebenso schlaue Antwort."),
            ["نَجْمَةً", "النُّجُومَ"],
            [
                ("Welche Form steht nach «كَمْ» (wie viele)?", "مَا الصِّيغَةُ بَعْدَ «كَمْ»؟", "كَمْ ______ فِي السَّمَاءِ؟", ["نَجْمَةً", "نُجُومٌ", "نَجْمَتَانِ"], 0, "Nach كَمْ steht im Arabischen immer der Singular mit ـًا (نَجْمَةً)!", "بَعْدَ (كَمْ) الاسْتِفْهَامِيَّةِ يَأْتِي مُفْرَدٌ مَنْصُوبٌ."),
                ("Was ist der Plural von «نَجْمَة» (Stern)?", "مَا جَمْعُ «نَجْمَة»؟", "نَجْمَة ←", ["نُجُوم", "نَجْمَتَانِ", "أَنْجَامِي"], 0, "نُجُوم ist der gebrochene Plural von نَجْم / نَجْمَة.", "جَمْعُ تَكْسِيرٍ."),
                ("Welches Fragewort bedeutet „wie“?", "أَيُّ أَدَاةِ اسْتِفْهَامٍ تَعْنِي «كيف»؟", "______ تَعْرِفُ ذَلِكَ؟", ["كَيْفَ", "أَيْنَ", "مَنْ"], 0, "كَيْفَ = wie, أَيْنَ = wo, مَنْ = wer.", "كَيْفَ لِلسُّؤَالِ عَنِ الحَالِ أَوِ الطَّرِيقَةِ."),
            ],
            [
                ("Womit verglich Nasreddin die Zahl der Sterne?", "بِمَاذَا قَارَنَ جُحَا عَدَدَ النُّجُومِ؟", ["Mit den Haaren am Schwanz seines Esels", "Mit den Blättern im Garten", "Mit den Büchern in der Schule"], ["بِشَعَرَاتِ ذَيْلِ حِمَارِهِ", "بِأَوْرَاقِ الحَدِيقَةِ", "بِكُتُبِ المَدْرَسَةِ"], 0),
                ("Was sollte der Mann tun, falls er Nasreddin nicht glaubt?", "مَاذَا طَلَبَ جُحَا مِنَ الرَّجُلِ إِذَا لَمْ يُصَدِّقْهُ؟", ["Selbst nachzählen!", "Einen Esel kaufen", "Nach Hause gehen"], ["أَنْ يَعُدَّ النُّجُومَ وَالشَّعَرَاتِ بِنَفْسِهِ", "أَنْ يَشْتَرِيَ حِمَارًا", "أَنْ يَعُودَ لِلْبَيْتِ"], 0),
            ],
        ),
        (
            "أَيْنَ مَرْكَزُ الأَرْضِ؟",
            "Wo genau ist die Mitte der Erde?",
            "stars_sky",
            [
                ("اجْتَمَعَ ثَلَاثَةُ مُسَافِرِينَ وَسَأَلُوا جُحَا: أَيْنَ مَرْكَزُ الأَرْضِ بِالضَّبْطِ؟", "idschtamaʿa thalāthatu musāfirīna wa-saʾalū dschuḥā: ayna markazu l-arḍi bi-ḍ-ḍabṭi?", "Drei Reisende versammelten sich und fragten Nasreddin: Wo genau ist die Mitte der Erde?", "Plural مُسَافِرِينَ + أَيْنَ"),
                ("نَزَلَ جُحَا وَأَشَارَ بِعَصَاهُ تَحْتَ قَدَمِ حِمَارِهِ الأَمَامِيَّةِ وَقَالَ: هُنَا تَمَامًا!", "nazala dschuḥā wa-aschāra bi-ʿaṣāhu taḥta qadami ḥimārihi l-amāmiyyati wa-qāla: hunā tamāman!", "Nasreddin stieg ab, zeigte mit seinem Stock unter den Vorderhuf seines Esels und sagte: Genau hier!", "قَدَمِ حِمَارِهِ"),
                ("تَعَجَّبَ المُسَافِرُونَ وَقَالُوا: مَا الدَّلِيلُ عَلَى كَلَامِكَ؟", "taʿaddschaba l-musāfirūna wa-qālū: mā d-dalīlu ʿalā kalāmika?", "Die Reisenden staunten und fragten: Was ist der Beweis für deine Worte?", "Gesunder Plural المُسَافِرُونَ"),
                ("قَالَ جُحَا: الأَرْضُ كُرَةٌ، وَإِنْ شَكَكْتُمْ فَقِيسُوهَا بِالمِتْرِ مِنْ هُنَا إِلَى كُلِّ الاتِّجَاهَاتِ!", "qāla dschuḥā: al-arḍu kuratun, wa-in schakaktum fa-qīsūhā bi-l-mitri min hunā ilā kulli l-ittidschāhāti!", "Nasreddin sagte: Die Erde ist eine Kugel – wenn ihr zweifelt, messt sie einfach von hier in alle Richtungen nach!", "Plural الاتِّجَاهَات"),
            ],
            ("عَلَى سَطْحِ الأَرْضِ الكُرَوِيَّةِ كُلُّ مَكَانٍ يُمْكِنُ أَنْ يَكُونَ مَرْكَزًا!", "ʿalā saṭḥi l-arḍi l-kurawiyyati kullu makānin yumkinu an yakūna markazan!", "Auf einer runden Erde ist jeder Punkt zugleich der Mittelpunkt!"),
            ["مُسَافِرِينَ", "الأَرْضُ"],
            [
                ("Bilde den Dual (2 Reisende) von «مُسَافِر»:", "حَوِّلْ «مُسَافِر» إِلَى المُثَنَّى:", "وَصَلَ ______ إِلَى القَرْيَةِ.", ["مُسَافِرَانِ", "مُسَافِرُونَ", "مُسَافِرٌ"], 0, "Der Dual (genau zwei) hängt ـانِ an → مُسَافِرَانِ.", "المُثَنَّى المَرْفُوعُ يَنْتَهِي بِـ(ـانِ)."),
                ("Wähle den gesunden männlichen Plural (Nominativ):", "اخْتَرِ الجَمْعَ السَّالِمَ المَرْفُوعَ:", "تَعَجَّبَ ______ مِنْ جَوَابِ جُحَا.", ["المُسَافِرُونَ", "المُسَافِرُ", "المُسَافِرَانِ"], 0, "Gesunder maskuliner Plural im Nominativ endet auf ـونَ → المُسَافِرُونَ.", "جَمْعُ المُذَكَّرِ السَّالِمُ المَرْفُوعُ بِالوَاوِ وَالنُّونِ."),
                ("Welches Fragewort fragt nach dem Ort?", "أَيُّ أَدَاةٍ لِلْمَكَانِ؟", "______ مَرْكَزُ الأَرْضِ؟", ["أَيْنَ", "مَتَى", "كَمْ"], 0, "أَيْنَ = wo, مَتَى = wann, كَمْ = wie viele.", "أَيْنَ لِلسُّؤَالِ عَنِ المَكَانِ."),
            ],
            [
                ("Wohin zeigte Nasreddin als Mitte der Erde?", "إِلَى أَيْنَ أَشَارَ جُحَا كَمَرْكَزٍ لِلْأَرْضِ؟", ["Genau unter den Huf seines Esels", "Auf einen fernen Berg", "Auf das Meer"], ["تَحْتَ قَدَمِ حِمَارِهِ", "إِلَى جَبَلٍ بَعِيدٍ", "إِلَى البَحْرِ"], 0),
                ("Warum hat Nasreddin sogar physikalisch gar nicht unrecht?", "لِمَاذَا يَبْدُو كَلَامُ جُحَا ذَكِيًّا عِلْمِيًّا؟", ["Weil die Erdoberfläche rund wie eine Kugel ist", "Weil sein Esel sehr groß ist", "Weil er eine Landkarte hatte"], ["لِأَنَّ سَطْحَ الأَرْضِ كُرَوِيٌّ", "لِأَنَّ الحِمَارَ كَبِيرٌ", "لِأَنَّ مَعَهُ خَرِيطَةً"], 0),
            ],
        ),
        (
            "دَجَاجَتَانِ أَمْ دِيكٌ وَاحِدٌ؟",
            "Zwei Hühner oder ein Hahn?",
            "pot",
            [
                ("فِي السُّوقِ رَأَى جُحَا بَبَّغَاءً صَغِيرًا يُبَاعُ بِمِائَةِ دِينَارٍ!", "fī s-sūqi raʾā dschuḥā babbaghāʾan ṣaghīran yubāʿu bi-miʾati dīnārin!", "Auf dem Markt sah Nasreddin einen kleinen Papagei, der für hundert Dinar verkauft wurde!", "Zahl + Preis"),
                ("تَعَجَّبَ جُحَا وَأَحْضَرَ دِيكًا كَبِيرًا وَدَجَاجَتَيْنِ فِي اليَوْمِ التَّالِي وَطَلَبَ مِائَتَيْ دِينَارٍ!", "taʿaddschaba dschuḥā wa-aḥḍara dīkan kabīran wa-dschadschādschatayni fī l-yaumi t-tālī wa-ṭalaba miʾatay dīnārin!", "Nasreddin staunte, brachte am nächsten Tag einen großen Hahn und zwei Hühner mit und verlangte zweihundert Dinar!", "Dual دَجَاجَتَيْنِ / مِائَتَيْ"),
                ("قَالَ النَّاسُ: البَبَّغَاءُ غَالٍ لِأَنَّهُ يَتَكَلَّمُ! وَمَاذَا تَفْعَلُ طُيُورُكَ؟", "qāla n-nāsu: al-babbaghāʾu ghālin li-annahu yatakallamu! wa-mādhā tafʿalu ṭuyūruka?", "Die Leute sagten: Der Papagei ist teuer, weil er spricht! Und was können deine Vögel?", "Plural طُيُور + مَاذَا"),
                ("قَالَ جُحَا: إِذَا كَانَ البَبَّغَاءُ يَتَكَلَّمُ، فَدِيكِي وَدَجَاجَتَايَ يُفَكِّرُونَ فِي صَمْتٍ عَمِيقٍ!", "qāla dschuḥā: idhā kāna l-babbaghāʾu yatakallamu, fa-dīkī wa-dschadschādschatāya yufakkirūna fī ṣamtin ʿamīqin!", "Nasreddin sagte: Wenn der Papagei redet, dann denken mein Hahn und meine zwei Hühner eben in tiefer Stille!", "Pointe!"),
            ],
            ("التَّفْكِيرُ الهَادِئُ أَحْيَانًا أَغْلَى مِنَ الكَلَامِ الكَثِيرِ.", "at-tafkīru l-hādiʾu aḥyānan aghlā mina l-kalāmi l-kathīri.", "Ruhiges Nachdenken ist manchmal wertvoller als vieles Reden."),
            ["البَبَّغَاءُ", "طُيُورُكَ"],
            [
                ("Bilde den Dual von «دَجَاجَة» (zwei Hühner, Nominativ):", "ثَنِّ كَلِمَةَ «دَجَاجَة»:", "عِنْدِي ______ فِي الحَدِيقَةِ.", ["دَجَاجَتَانِ", "دَجَاجٌ", "دَجَاجَةٌ"], 0, "ة wird zu ت + ـانِ → دَجَاجَتَانِ!", "تُفْتَحُ التَّاءُ المَرْبُوطَةُ وَنُضِيفُ (ـانِ)."),
                ("Was ist der gebrochene Plural von «طَائِر» (Vogel)?", "مَا جَمْعُ «طَائِر»؟", "طَائِر ←", ["طُيُور", "طَائِرَانِ", "طَائِرَاتِي"], 0, "طُيُور (Vögel) ist der häufige gebrochene Plural.", "جَمْعُ تَكْسِيرٍ."),
                ("Welches Fragewort bedeutet „was“ (vor einem Verb)?", "اخْتَرْ أَدَاةَ السُّؤَالِ:", "______ تَفْعَلُ طُيُورُكَ؟", ["مَاذَا", "أَيْنَ", "مَتَى"], 0, "مَاذَا fragt nach „was?“ vor einem Verb.", "مَاذَا لِلسُّؤَالِ عَنْ غَيْرِ العَاقِلِ قَبْلَ الفِعْلِ."),
            ],
            [
                ("Warum kostete der Papagei hundert Dinar?", "لِمَاذَا كَانَ البَبَّغَاءُ غَالِيًا؟", ["Weil er sprechen konnte", "Weil er sehr groß war", "Weil er goldene Federn hatte"], ["لِأَنَّهُ يَتَكَلَّمُ", "لِأَنَّهُ كَبِيرٌ جِدًّا", "لِأَنَّ رِيشَهُ ذَهَبِيٌّ"], 0),
                ("Was sagte Nasreddin über seine eigenen Vögel?", "مَاذَا قَالَ جُحَا عَنْ طُيُورِهِ؟", ["Sie denken in tiefer Stille", "Sie singen Lieder", "Sie lesen Bücher"], ["إِنَّهَا تُفَكِّرُ فِي صَمْتٍ عَمِيقٍ", "إِنَّهَا تُغَنِّي", "إِنَّهَا تَقْرَأُ كُتُبًا"], 0),
            ],
        ),
        (
            "الأَسْئِلَةُ الثَّلَاثَةُ",
            "Die drei weisen Fragen",
            "court_judge",
            [
                ("وَصَلَ عَالِمٌ كَبِيرٌ إِلَى المَدِينَةِ وَطَرَحَ ثَلَاثَةَ أَسْئِلَةٍ صَعْبَةٍ.", "waṣala ʿālimun kabīrun ilā l-madīnati wa-ṭaraḥa thalāthata asʾilatin ṣaʿbatin.", "Ein großer Gelehrter kam in die Stadt und stellte drei schwierige Fragen.", "Plural أَسْئِلَة"),
                ("تَقَدَّمَ جُحَا لِلْإِجَابَةِ، فَسَأَلَ العَالِمُ: مَتَى يَبْدَأُ الفَرَحُ؟ وَأَيْنَ تَنْتَهِي المَعْرِفَةُ؟", "taqaddama dschuḥā li-l-idschābati, fa-saʾala l-ʿālimu: matā yabdaʾu l-faraḥu? wa-ayna tantahī l-maʿrifatu?", "Nasreddin trat vor; der Gelehrte fragte: Wann beginnt die Freude? Und wo endet das Wissen?", "مَتَى / أَيْنَ"),
                ("أَجَابَ جُحَا: يَبْدَأُ الفَرَحُ بِالشُّكْرِ، وَالمَعْرِفَةُ بَحْرٌ بِلَا نِهَايَةٍ!", "adschāba dschuḥā: yabdaʾu l-faraḥu bi-sch-schukri, wa-l-maʿrifatu baḥrun bi-lā nihāyatin!", "Nasreddin antwortete: Die Freude beginnt mit Dankbarkeit, und das Wissen ist ein Meer ohne Ende!", "Weisheit"),
                ("ثُمَّ سَأَلَ العَالِمُ: وَلِمَاذَا نَسْأَلُ دَائِمًا؟ فَقَالَ جُحَا: لِأَنَّ السُّؤَالَ الجَيِّدَ نِصْفُ العِلْمِ!", "thumma saʾala l-ʿālimu: wa-li-mādhā nasʾalu dāʾiman? fa-qāla dschuḥā: li-anna s-suʾāla l-dschayyida niṣfu l-ʿilmi!", "Dann fragte der Gelehrte: Und warum fragen wir immer? Nasreddin lächelte: Weil eine gute Frage die Hälfte des Wissens ist!", "لِمَاذَا"),
            ],
            ("مَنْ يَتَوَاضَعُ لِلْعِلْمِ يَزْدَادُ حِكْمَةً كُلَّ يَوْمٍ.", "man yatawāḍaʿu li-l-ʿilmi yazdādu ḥikmatan kulla yaumin.", "Wer demütig bleibt beim Lernen, wird jeden Tag weiser."),
            ["أَسْئِلَةٍ", "الفَرَحُ"],
            [
                ("Was ist der Plural von «سُؤَال» (Frage)?", "مَا جَمْعُ «سُؤَال»؟", "سُؤَال ←", ["أَسْئِلَة", "سُؤَالَانِ", "سُؤَالُونَ"], 0, "أَسْئِلَة ist der gebrochene Plural von سُؤَال.", "جَمْعُ تَكْسِيرٍ مَشْهُورٌ."),
                ("Welches Fragewort bedeutet „wann“?", "اخْتَرْ أَدَاةَ الزَّمَانِ:", "______ يَبْدَأُ الفَرَحُ؟", ["مَتَى", "أَيْنَ", "مَنْ"], 0, "مَتَى fragt nach dem Zeitpunkt („wann?“).", "مَتَى لِلسُّؤَالِ عَنِ الزَّمَانِ."),
                ("Welches Fragewort bedeutet „warum“?", "اخْتَرْ أَدَاةَ السَّبَبِ:", "______ نَسْأَلُ دَائِمًا؟", ["لِمَاذَا", "كَمْ", "كَيْفَ"], 0, "لِمَاذَا = warum?, كَمْ = wie viele?, كَيْفَ = wie?.", "لِمَاذَا لِلسُّؤَالِ عَنِ السَّبَبِ."),
            ],
            [
                ("Womit beginnt laut Nasreddin die Freude?", "بِمَاذَا يَبْدَأُ الفَرَحُ كَمَا قَالَ جُحَا؟", ["Mit Dankbarkeit", "Mit Gold", "Mit Eile"], ["بِالشُّكْرِ", "بِالذَّهَبِ", "بِالعَجَلَةِ"], 0),
                ("Was ist laut Nasreddin die Hälfte des Wissens?", "مَا نِصْفُ العِلْمِ فِي رَأْيِ جُحَا؟", ["Eine gute Frage", "Ein dickes Heft", "Eine lange Reise"], ["السُّؤَالُ الجَيِّدُ", "دَفْتَرٌ كَبِيرٌ", "سَفَرٌ طَوِيلٌ"], 0),
            ],
        ),
        (
            "تَوْزِيعُ الجَوْزِ",
            "Nasreddin verteilt Walnüsse",
            "walnut_tree",
            [
                ("اجْتَمَعَ الأَطْفَالُ حَوْلَ جُحَا وَمَعَهُمْ كِيسَانِ مِنَ الجَوْزِ.", "idschtamaʿa l-aṭfālu ḥaula dschuḥā wa-maʿahum kīsāni mina l-dschauzi.", "Die Kinder versammelten sich um Nasreddin mit zwei Säcken voller Walnüsse.", "Plural الأَطْفَال + Dual كِيسَانِ"),
                ("طَلَبَ الأَطْفَالُ مِنْ جُحَا أَنْ يُوَزِّعَ الجَوْزَ بَيْنَهُمْ بِالعَدْلِ.", "ṭalaba l-aṭfālu min dschuḥā an yuwazziʿa l-dschauza baynahum bi-l-ʿadli.", "Die Kinder baten Nasreddin, die Walnüsse gerecht unter ihnen zu verteilen.", "بَيْنَهُمْ"),
                ("سَأَلَ جُحَا: هَلْ أُوَزِّعُهَا كَتَوْزِيعِ البَشَرِ أَمْ كَتَوْزِيعِ السَّمَاءِ؟ فَقَالُوا: كَتَوْزِيعِ السَّمَاءِ!", "saʾala dschuḥā: hal uwazziʿuhā ka-tauzīʿi l-baschari am ka-tauzīʿi s-samāʾi? fa-qālū: ka-tauzīʿi s-samāʾi!", "Nasreddin fragte: Soll ich nach Menschen-Art verteilen oder nach Himmels-Art? Sie riefen: Nach Himmels-Art!", "هَلْ ... أَمْ"),
                ("فَأَعْطَى طِفْلًا عَشْرَ جَوْزَاتٍ وَآخَرَ جَوْزَتَيْنِ ثُمَّ ابْتَسَمَ وَقَسَمَهَا بِالتَّسَاوِي لِيُعَلِّمَهُمْ أَنَّ العَطَاءَ يُشَارَكُ بَيْنَ الجَمِيعِ!", "fa-aʿṭā ṭiflan ʿaschra dschauzātin wa-ākhara dschauzatayni thumma btasama wa-qasamahā bi-t-tasāwī li-yuʿallimahum anna l-ʿaṭāʾa yuschāraku bayna l-dschamīʿi!", "Da gab er einem Kind zehn Nüsse und einem anderen zwei – und lächelte dann und teilte sie gerecht auf, um ihnen zu zeigen, dass wir alle miteinander teilen sollen!", "جَوْزَاتٍ / جَوْزَتَيْنِ"),
            ],
            ("المُشَارَكَةُ وَالعَدْلُ يَجْعَلَانِ الجَمِيعَ سُعَدَاءَ.", "al-muschārakatu wa-l-ʿadlu yadschʿalāni l-dschamīʿa suʿadāʾa.", "Teilen und Gerechtigkeit machen alle froh."),
            ["الأَطْفَالُ", "جَوْزَتَيْنِ"],
            [
                ("Was bedeutet «كِيسَانِ»?", "مَا مَعْنَى «كِيسَانِ»؟", "اخْتَرْ:", ["Zwei Säcke", "Ein Sack", "Viele Säcke"], 0, "Die Dual-Endung ـانِ bedeutet immer genau ZWEI!", "ـانِ لِلْمُثَنَّى (اثنين)."),
                ("Wähle den gesunden weiblichen Plural von «جَوْزَة» (Walnüsse):", "اخْتَرْ جَمْعَ المُؤَنَّثِ السَّالِمَ:", "أَعْطَاهُ عَشْرَ ______.", ["جَوْزَاتٍ", "جَوْزَتَانِ", "جَوْزَةٌ"], 0, "Gesunder weiblicher Plural endet auf ـات → جَوْزَاتٍ.", "جَمْعُ المُؤَنَّثِ السَّالِمُ يَنْتَهِي بِـ(ات)."),
                ("Was ist der Plural von «طِفْل» (Kind)?", "مَا جَمْعُ «طِفْل»؟", "طِفْل ←", ["أَطْفَال", "طِفْلَانِ", "طِفْلُونَ"], 0, "أَطْفَال ist der gebrochene Plural von طِفْل.", "جَمْعُ تَكْسِيرٍ."),
            ],
            [
                ("Was brachten die Kinder zu Nasreddin?", "مَاذَا أَحْضَرَ الأَطْفَالُ إِلَى جُحَا؟", ["Zwei Säcke voller Walnüsse", "Drei Bücher", "Einen großen Topf"], ["كِيسَيْنِ مِنَ الجَوْزِ", "ثَلَاثَةَ كُتُبٍ", "قِدْرًا كَبِيرَةً"], 0),
                ("Was wollte Nasreddin den Kindern beibringen?", "مَاذَا أَرَادَ جُحَا أَنْ يُعَلِّمَ الأَطْفَالَ؟", ["Dass man Gaben gerecht miteinander teilt", "Dass man schnell rennt", "Dass man Nüsse versteckt"], ["أَنَّ العَطَاءَ يُشَارَكُ بِالعَدْلِ بَيْنَ الجَمِيعِ", "السُّرْعَةَ فِي الرَّكْضِ", "إِخْفَاءَ الجَوْزِ"], 0),
            ],
        ),
    ],
    "unit6_clauses_comp": [
        (
            "الشَّمْسُ أَمِ القَمَرُ أَنْفَعُ؟",
            "Ist der Mond nützlicher als die Sonne?",
            "moon_well",
            [
                ("سَأَلَ أَحَدُ الأَصْدِقَاءِ جُحَا: أَيُّهُمَا أَنْفَعُ لِلنَّاسِ، الشَّمْسُ أَمِ القَمَرُ؟", "saʾala aḥadu l-aṣdiqāʾi dschuḥā: ayyuhumā anfaʿu li-n-nāsi, asch-schamsu am al-qamaru?", "Ein Freund fragte Nasreddin: Was ist nützlicher für die Menschen – die Sonne oder der Mond?", "Komparativ أَنْفَعُ"),
                ("فَكَّرَ جُحَا قَلِيلًا ثُمَّ قَالَ: بِالطَّبْعِ القَمَرُ أَنْفَعُ مِنَ الشَّمْسِ!", "fakkara dschuḥā qalīlan thumma qāla: bi-ṭ-ṭabʿi l-qamaru anfaʿu mina sch-schamsi!", "Nasreddin überlegte kurz und sagte: Natürlich ist der Mond nützlicher als die Sonne!", "أَنْفَعُ مِنَ"),
                ("تَعَجَّبَ الصَّدِيقُ وَسَأَلَ: لِمَاذَا تَقُولُ ذَلِكَ يَا جُحَا؟", "taʿaddschaba ṣ-ṣadīqu wa-saʾala: li-mādhā taqūlu dhālika yā dschuḥā?", "Der Freund staunte und fragte: Warum sagst du das, Nasreddin?", "Frage"),
                ("قَالَ جُحَا: لِأَنَّ القَمَرَ يُضِيءُ فِي اللَّيْلِ عِنْدَمَا يَكُونُ الظَّلَامُ، أَمَّا الشَّمْسُ فَتَطْلُعُ فِي النَّهَارِ وَالدُّنْيَا مُضِيئَةٌ أَصْلًا!", "qāla dschuḥā: li-anna l-qamara yuḍīʾu fī l-layli ʿindamā yakūnu ẓ-ẓalāmu, ammā sch-schamsu fa-taṭluʿu fī n-nahāri wa-d-dunyā muḍīʾatun aṣlan!", "Nasreddin erklärte: Weil der Mond nachts leuchtet, wenn es dunkel ist – die Sonne aber kommt am Tag, wenn es sowieso schon hell ist!", "لِأَنَّ + عِنْدَمَا"),
            ],
            ("أَحْيَانًا نَنْسَى السَّبَبَ الحَقِيقِيَّ وَرَاءَ النِّعَمِ اليَوْمِيَّةِ!", "aḥyānan nansā s-sababa l-ḥaqīqiyya warāʾa n-niʿami l-yaumiyyati!", "Manchmal vergessen wir die eigentliche Ursache der alltäglichen Wunder!"),
            ["أَنْفَعُ", "الظَّلَامُ"],
            [
                ("Bilde den Komparativ „nützlicher als“ (نَافِع):", "اخْتَرِ اسْمَ التَّفْضِيلِ:", "القَمَرُ ______ مِنَ الشَّمْسِ.", ["أَنْفَعُ", "نَافِعٌ", "نَافِعَةٌ"], 0, "Muster أَفْعَلُ مِنْ → أَنْفَعُ مِنْ („nützlicher als“).", "وَزْنُ (أَفْعَلُ) لِلْمُقَارَنَةِ."),
                ("Wähle das richtige Verbindungswort für „weil“:", "اخْتَرْ أَدَاةَ السَّبَبِ:", "القَمَرُ مُهِمٌّ ______ يُضِيءُ فِي اللَّيْلِ.", ["لِأَنَّهُ", "لَكِنَّهُ", "إِذَا"], 0, "لِأَنَّهُ = „weil er“ (لِأَنَّ + هُ).", "لِأَنَّ تَرْبِطُ السَّبَبَ بِالنَّتِيجَةِ."),
                ("Was bedeutet «عِنْدَمَا يَكُونُ الظَّلَامُ»?", "مَا مَعْنَى «عِنْدَمَا يَكُونُ الظَّلَامُ»؟", "اخْتَرْ:", ["Wenn es dunkel ist", "Obwohl es hell ist", "Vor dem Morgen"], 0, "عِنْدَمَا leitet einen Zeitsatz ein („wenn / als“).", "عِنْدَمَا أَدَاةُ رَبْطٍ زَمَنِيَّةٌ."),
            ],
            [
                ("Was hält Nasreddin scherzhaft für nützlicher?", "مَا الأَنْفَعُ فِي رَأْيِ جُحَا الطَّرِيفِ؟", ["Den Mond", "Die Wolken", "Den Wind"], ["القَمَرُ", "السَّحَابُ", "الرِّيحُ"], 0),
                ("Wie begründet er seine lustige Antwort?", "كَيْفَ عَلَّلَ جُحَا إِجَابَتَهُ؟", ["Der Mond leuchtet im Dunkeln, die Sonne nur wenn es ohnehin hell ist", "Der Mond ist wärmer", "Der Mond ist größer"], ["القَمَرُ يُضِيءُ فِي الظَّلَامِ وَالشَّمْسُ تَطْلُعُ فِي النَّهَارِ", "القَمَرُ أَدْفَأُ", "القَمَرُ أَكْبَرُ"], 0),
            ],
        ),
        (
            "شَجَرَةُ الجَوْزِ وَاليَقْطِينِ",
            "Die Walnuss und der große Kürbis",
            "walnut_tree",
            [
                ("اسْتَلْقَى جُحَا تَحْتَ شَجَرَةِ جَوْزٍ عَالِيَةٍ، وَبِقُرْبِهِ حَقْلُ يَقْطِينٍ كَبِيرٍ.", "istalqā dschuḥā taḥta schadscharati dschauzin ʿāliyatin, wa-bi-qurbihi ḥaqlu yaqṭīnin kabīrin.", "Nasreddin lag unter einem hohen Walnussbaum, und neben ihm war ein Feld mit großen Kürbissen.", "Szene"),
                ("قَالَ جُحَا: عَجِيبٌ! الشَّجَرَةُ العَالِيَةُ تَحْمِلُ جَوْزًا صَغِيرًا، لَكِنَّ النَّبْتَةَ الضَّعِيفَةَ تَحْمِلُ يَقْطِينًا أَكْبَرَ بِكَثِيرٍ!", "qāla dschuḥā: ʿadschībun! asch-schadscharatu l-ʿāliyatu taḥmilu dschauzan ṣaghīran, lākinna n-nabtata ḍ-ḍaʿīfata taḥmilu yaqṭīnan akbara bi-kathīrin!", "Nasreddin dachte: Merkwürdig! Der hohe Baum trägt kleine Nüsse, aber die dünne Pflanze trägt viel größere Kürbisse!", "لَكِنَّ + Komparativ أَكْبَرَ"),
                ("عِنْدَمَا هَبَّتِ الرِّيحُ سَقَطَتْ جَوْزَةٌ صَغِيرَةٌ فَوْقَ رَأْسِ جُحَا مُبَاشَرَةً!", "ʿindamā habbati r-rīḥu saqaṭat dschauzatun ṣaghīratun fauqa raʾsi dschuḥā mubāscharatan!", "Als der Wind wehte, fiel eine kleine Walnuss direkt auf Nasreddins Kopf!", "عِنْدَمَا (als)"),
                ("قَامَ جُحَا مُبْتَسِمًا وَقَالَ: سُبْحَانَ اللَّهِ! لَوْ كَانَتْ يَقْطِينَةً لَضَاعَ رَأْسِي!", "qāma dschuḥā mubtasiman wa-qāla: subḥāna llāhi! lau kānat yaqṭīnatan la-ḍāʿa raʾsī!", "Nasreddin stand lächelnd auf und rief: Welch Weisheit! Wäre das ein Kürbis gewesen, wäre mein Kopf hinüber!", "Bedingung لَوْ ... لَـ"),
            ],
            ("فِي كُلِّ شَيْءٍ فِي الطَّبِيعَةِ حِكْمَةٌ لَا نَرَاهَا إِلَّا بِالتَّجْرِبَةِ.", "fī kulli schayʾin fī ṭ-ṭabīʿati ḥikmatun lā narāhā illā bi-t-tadschribati.", "In der Natur steckt mehr Weisheit, als man auf den ersten Blick sieht."),
            ["يَقْطِينًا", "رَأْسِ"],
            [
                ("Bilde „größer als“ mit «كَبِير»:", "اخْتَرِ المُقَارَنَةَ الصَّحِيحَةَ:", "اليَقْطِينَةُ ______ مِنَ الجَوْزَةِ.", ["أَكْبَرُ", "كَبِيرَةٌ", "الكَبِيرُ"], 0, "Komparativ أَكْبَرُ bleibt auch bei weiblichem Subjekt unverändert!", "اسْمُ التَّفْضِيلِ (أَكْبَرُ) يَبْقَى بِصِيغَةٍ وَاحِدَةٍ."),
                ("Welches Wort bedeutet „aber“?", "اخْتَرْ أَدَاةَ الِاسْتِدْرَاكِ:", "الجَوْزَةُ صَغِيرَةٌ، ______ اليَقْطِينَةَ كَبِيرَةٌ.", ["لَكِنَّ", "لِأَنَّ", "إِذَا"], 0, "لَكِنَّ verbindet zwei Gegensätze („aber“).", "لَكِنَّ لِلِاسْتِدْرَاكِ."),
                ("Was drückt «لَوْ كَانَتْ يَقْطِينَةً...» aus?", "مَا مَعْنَى «لَوْ كَانَتْ...»؟", "اخْتَرْ:", ["Wäre sie ein Kürbis gewesen (Bedingung)", "Weil sie ein Kürbis ist", "Wann kommt der Kürbis"], 0, "لَوْ leitet eine irreale Bedingung („wenn/wäre …“) ein.", "لَوْ حَرْفُ شَرْطٍ."),
            ],
            [
                ("Was fiel Nasreddin plötzlich auf den Kopf?", "مَاذَا سَقَطَ فَوْقَ رَأْسِ جُحَا؟", ["Eine kleine Walnuss", "Ein großer Kürbis", "Ein Apfel"], ["جَوْزَةٌ صَغِيرَةٌ", "يَقْطِينَةٌ كَبِيرَةٌ", "تُفَّاحَةٌ"], 0),
                ("Was erkannte Nasreddin sofort nach dem Treffer?", "مَاذَا أَدْرَكَ جُحَا بَعْدَ سُقُوطِ الجَوْزَةِ؟", ["Wie weise es ist, dass Kürbisse nicht auf hohen Bäumen wachsen", "Dass er einen Helm braucht", "Dass Walnüsse nicht schmecken"], ["الحِكْمَةَ مِنْ أَنَّ اليَقْطِينَ لَا يَنْمُو فَوْقَ الأَشْجَارِ العَالِيَةِ", "أَنَّهُ يَحْتَاجُ خُوذَةً", "أَنَّ الجَوْزَ غَيْرُ لَذِيذٍ"], 0),
            ],
        ),
        (
            "أَنْتَ أَيْضًا عَلَى حَقٍّ!",
            "Richter Nasreddin: „Auch du hast recht!“",
            "court_judge",
            [
                ("عِنْدَمَا كَانَ جُحَا قَاضِيًا، جَاءَ إِلَيْهِ رَجُلَانِ يَخْتَصِمَانِ.", "ʿindamā kāna dschuḥā qāḍiyan, dschāʾa ilayhi radschulāni yakhtaṣimāni.", "Als Nasreddin Richter war, kamen zwei streitende Männer zu ihm.", "عِنْدَمَا + Dual رَجُلَانِ"),
                ("اسْتَمَعَ جُحَا لِلْأَوَّلِ بِاهْتِمَامٍ وَقَالَ: كَلَامُكَ صَحِيحٌ، أَنْتَ عَلَى حَقٍّ!", "istamaʿa dschuḥā li-l-awwali bi-htimāmin wa-qāla: kalāmuka ṣaḥīḥun, anta ʿalā ḥaqqin!", "Nasreddin hörte dem Ersten aufmerksam zu und sagte: Deine Worte stimmen, du hast recht!", "Direkte Rede"),
                ("ثُمَّ تَكَلَّمَ الثَّانِي وَشَرَحَ قِصَّتَهُ، فَقَالَ جُحَا: أَنْتَ أَيْضًا عَلَى حَقٍّ!", "thumma takallama th-thānī wa-scharaḥa qiṣṣatahu, fa-qāla dschuḥā: anta ayḍan ʿalā ḥaqqin!", "Dann sprach der Zweite und erklärte seine Sicht, und Nasreddin sagte: Auch du hast recht!", "Erzählung"),
                ("هَمَسَتْ زَوْجَتُهُ: لَكِنَّهُمَا لَا يُمْكِنُ أَنْ يَكُونَا عَلَى حَقٍّ مَعًا! فَأَجَابَ جُحَا: صَدَقْتِ، وَأَنْتِ أَيْضًا عَلَى حَقٍّ!", "hamasat zaudschatuhu: lākinnahumā lā yumkinu an yakūnā ʿalā ḥaqqin maʿan! fa-adschāba dschuḥā: ṣadaqti, wa-anti ayḍan ʿalā ḥaqqin!", "Seine Frau flüsterte: Aber sie können doch nicht beide zugleich recht haben! Nasreddin erwiderte: Stimmt, und du hast auch recht!", "لَكِنَّهُمَا + Pointe"),
            ],
            ("القَرَارُ العَادِلُ يَتَطَلَّبُ سَمَاعَ الجَمِيعِ ثُمَّ الحُكْمَ بِحَزْمٍ.", "al-qarāru l-ʿādilu yataṭallabu samāʿa l-dschamīʿi thumma l-ḥukma bi-ḥazmin.", "Gerechtigkeit heißt, alle anzuhören – und dann klar zu entscheiden."),
            ["قَاضِيًا", "زَوْجَتُهُ"],
            [
                ("Was bedeutet «عِنْدَمَا كَانَ جُحَا قَاضِيًا»?", "مَا مَعْنَى العِبَارَةِ؟", "اخْتَرْ:", ["Als Nasreddin Richter war", "Wenn Nasreddin schläft", "Weil er kein Richter ist"], 0, "عِنْدَمَا + Vergangenheit = „als …“.", "عِنْدَمَا لِلزَّمَانِ."),
                ("Wähle die richtige Form für „aber sie beide“ (لَكِنَّ + هُمَا):", "اخْتَرِ الصَّحِيحَ:", "______ لَا يُمْكِنُ أَنْ يَكُونَا عَلَى حَقٍّ.", ["لَكِنَّهُمَا", "لَكِنَّنِي", "لَكِنَّهَا"], 0, "لَكِنَّ + ـهُمَا (Dual „sie beide“) → لَكِنَّهُمَا.", "ـهُمَا ضَمِيرُ المُثَنَّى."),
                ("Bilde „gerechter als“ (عَادِل):", "اخْتَرِ التَّفْضِيلَ:", "الحُكْمُ الثَّانِي ______ مِنَ الأَوَّلِ.", ["أَعْدَلُ", "عَادِلٌ", "عَادِلَةٌ"], 0, "Muster أَفْعَلُ مِنْ → أَعْدَلُ مِنْ.", "وَزْنُ أَفْعَلَ لِلتَّفْضِيلِ."),
            ],
            [
                ("Was sagte Nasreddin zu beiden streitenden Männern?", "مَاذَا قَالَ جُحَا لِلرَّجُلَيْنِ المُتَخَاصِمَيْنِ؟", ["Dass beide recht haben", "Dass beide unrecht haben", "Dass sie morgen wiederkommen sollen"], ["إِنَّ كِلَيْهِمَا عَلَى حَقٍّ", "إِنَّ كِلَيْهِمَا مُخْطِئٌ", "أَنْ يَعُودَا غَدًا"], 0),
                ("Wie reagierte Nasreddin auf den Einwand seiner Frau?", "كَيْفَ رَدَّ جُحَا عَلَى زَوْجَتِهِ؟", ["Er sagte ihr: Auch du hast recht!", "Er wurde böse", "Er gab das Amt auf"], ["قَالَ لَهَا: وَأَنْتِ أَيْضًا عَلَى حَقٍّ!", "غَضِبَ مِنْهَا", "تَرَكَ القَضَاءَ"], 0),
            ],
        ),
        (
            "الحُفْرَةُ الكَبِيرَةُ فِي الحَدِيقَةِ",
            "Wohin mit der Erde aus dem Loch?",
            "tree_branch",
            [
                ("حَفَرَ جُحَا حُفْرَةً كَبِيرَةً فِي حَدِيقَتِهِ لِزِرَاعَةِ شَجَرَةٍ جَدِيدَةٍ.", "ḥafara dschuḥā ḥufratan kabīratan fī ḥadīqatihi li-zirāʿati schadscharatin dschadīdatin.", "Nasreddin grub ein großes Loch in seinem Garten, um einen neuen Baum zu pflanzen.", "لِـ (um zu)"),
                ("جَاءَ جَارُهُ وَسَأَلَ: أَيْنَ سَتَضَعُ هَذَا التُّرَابَ الكَثِيرَ إِذَا امْتَلَأَتِ الحَدِيقَةُ؟", "dschāʾa dschāruhu wa-saʾala: ayna sa-taḍaʿu hādhā t-turāba l-kathīra idhā mtalaʾati l-ḥadīqatu?", "Sein Nachbar kam und fragte: Wohin tust du all diese Erde, wenn der Garten voll wird?", "Bedingung إِذَا"),
                ("أَجَابَ جُحَا بِسُهُولَةٍ: سَأَحْفِرُ حُفْرَةً أَكْبَرَ وَأَضَعُ فِيهَا التُّرَابَ!", "adschāba dschuḥā bi-suhūlatin: sa-aḥfiru ḥufratan akbara wa-aḍaʿu fīhā t-turāba!", "Nasreddin antwortete locker: Ich grabe einfach ein größeres Loch und schütte die Erde hinein!", "Komparativ أَكْبَرَ"),
                ("قَالَ الجَارُ: وَأَيْنَ تَضَعُ تُرَابَ الحُفْرَةِ الثَّانِيَةِ؟ فَضَحِكَ جُحَا وَقَالَ: إِذَا فَكَّرْتَ قَلِيلًا سَتَجِدُ أَنَّنِي أَحْتَاجُ حُفْرَةً أَعْمَقَ فَقَط!", "qāla l-dschāru: wa-ayna taḍaʿu turāba l-ḥufrati th-thāniyati? fa-ḍaḥika dschuḥā wa-qāla: idhā fakkarta qalīlan sa-tadschidu annanī aḥtādschu ḥufratan aʿmaqa faqaṭ!", "Der Nachbar fragte: Und wohin mit der Erde aus dem zweiten Loch? Nasreddin lachte: Wenn du kurz nachdenkst, merkst du: Ich brauche einfach nur ein tieferes Loch!", "إِذَا + أَعْمَقَ"),
            ],
            ("بَعْضُ الحُلُولِ السَّرِيعَةِ تَخْلُقُ نَفْسَ المُشْكِلَةِ مِنْ جَدِيدٍ.", "baʿḍu l-ḥulūli s-sarīʿati takhluqu nafsa l-muschkilati min dschadīdin.", "Manche schnellen Lösungen schaffen genau dasselbe Problem noch einmal."),
            ["التُّرَابَ", "أَعْمَقَ"],
            [
                ("Bilde „tiefer“ (Komparativ von عَمِيق):", "اخْتَرِ اسْمَ التَّفْضِيلِ:", "أَحْتَاجُ حُفْرَةً ______.", ["أَعْمَقَ", "عَمِيقٌ", "العَمِيقَةَ"], 0, "عَمِيق → Komparativ أَعْمَقُ („tiefer“).", "عَمِيق ← أَعْمَق."),
                ("Wähle das Bedingungswort „wenn / falls“:", "اخْتَرْ أَدَاةَ الشَّرْطِ:", "______ فَكَّرْتَ جَيِّدًا سَتَجِدُ الحَلَّ.", ["إِذَا", "لِأَنَّ", "لَكِنَّ"], 0, "إِذَا leitet Bedingungssätze („wenn / falls“) ein.", "إِذَا أَدَاةُ شَرْطٍ."),
                ("Was bedeutet «لِزِرَاعَةِ شَجَرَةٍ»?", "مَا مَعْنَى «لِزِرَاعَةِ شَجَرَةٍ»؟", "اخْتَرْ:", ["Um einen Baum zu pflanzen", "Unter dem Baum", "Neben dem Garten"], 0, "لِـ + Verbalsubstantiv (زِرَاعَة) drückt den Zweck aus („um zu pflanzen“).", "لَامُ التَّعْلِيلِ لِلبَيَانِ وَالغَايَةِ."),
            ],
            [
                ("Wofür grub Nasreddin das erste Loch?", "لِمَاذَا حَفَرَ جُحَا الحُفْرَةَ الأُولَى؟", ["Um einen neuen Baum zu pflanzen", "Um Gold zu verstecken", "Für einen Brunnen"], ["لِزِرَاعَةِ شَجَرَةٍ جَدِيدَةٍ", "لِإِخْفَاءِ الذَّهَبِ", "لِحَفْرِ بِئْرٍ"], 0),
                ("Was wollte Nasreddin mit der ausgegrabenen Erde machen?", "مَاذَا أَرَادَ جُحَا أَنْ يَفْعَلَ بِالتُّرَابِ؟", ["Er wollte ein noch größeres Loch graben und sie dort hineinwerfen", "Er wollte sie verkaufen", "Er wollte sie ins Meer tragen"], ["حَفْرُ حُفْرَةٍ أَكْبَرَ وَوَضْعُ التُّرَابِ فِيهَا", "بَيْعُ التُّرَابِ", "نَقْلُهُ إِلَى البَحْرِ"], 0),
            ],
        ),
        (
            "جُحَا وَابْنُهُ وَالحِمَارُ",
            "Nasreddin, sein Sohn und der Esel",
            "donkey",
            [
                ("سَارَ جُحَا مَعَ ابْنِهِ الصَّغِيرِ وَحِمَارِهِمَا نَحْوَ السُّوقِ.", "sāra dschuḥā maʿa bnihi ṣ-ṣaghīri wa-ḥimārihimā naḥwa s-sūqi.", "Nasreddin ging mit seinem kleinen Sohn und ihrem Esel Richtung Markt.", "Dual-Possessiv حِمَارِهِمَا"),
                ("إِذَا رَكِبَ جُحَا قَالَ النَّاسُ: لَا رَحْمَةَ لِلطِّفْلِ! وَإِذَا رَكِبَ الابْنُ قَالُوا: لَا احْتِرَامَ لِلْأَبِ!", "idhā rakiba dschuḥā qāla n-nāsu: lā raḥmata li-ṭ-ṭifli! wa-idhā rakiba l-ibnu qālū: lā ḥtirāma li-l-abi!", "Wenn Nasreddin ritt, sagten die Leute: Kein Mitleid mit dem Kind! Und wenn der Sohn ritt, sagten sie: Kein Respekt vor dem Vater!", "إِذَا ... قَالُوا"),
                ("وَعِنْدَمَا رَكِبَا مَعًا قَالَ النَّاسُ: الحِمَارُ أَضْعَفُ مِنْ أَنْ يَحْمِلَ الاثْنَيْنِ! فَنَزَلَا وَمَشَيَا، فَضَحِكَ النَّاسُ مِنْهُمَا!", "wa-ʿindamā rakibā maʿan qāla n-nāsu: al-ḥimāru aḍʿafu min an yaḥmila l-ithnayni! fa-nazalā wa-maschayā, fa-ḍaḥika n-nāsu minhumā!", "Als beide zusammen ritten, riefen die Leute: Der Esel ist zu schwach für zwei! Da stiegen beide ab – und die Leute lachten sie aus!", "عِنْدَمَا + أَضْعَفُ مِنْ"),
                ("قَالَ جُحَا لِابْنِهِ بِحِكْمَةٍ: يَا بُنَيَّ، رِضَا النَّاسِ غَايَةٌ لَا تُدْرَكُ، فَافْعَلْ مَا تَرَاهُ صَوَابًا!", "qāla dschuḥā li-bnihi bi-ḥikmatin: yā bunayya, riḍā n-nāsi ghāyatun lā tudraku, fa-fʿal mā tarāhu ṣawāban!", "Nasreddin sagte weise zu seinem Sohn: Mein Sohn, es allen recht zu machen ist ein unerreichbares Ziel – tu einfach, was du für richtig hältst!", "Berühmte Moral!"),
            ],
            ("رِضَا النَّاسِ غَايَةٌ لَا تُدْرَكُ؛ اعْمَلِ الصَّوَابَ بِثِقَةٍ.", "riḍā n-nāsi ghāyatun lā tudraku; iʿmali ṣ-ṣawāba bi-thiqatin.", "Allen Menschen recht getan ist eine Kunst, die niemand kann."),
            ["النَّاسُ", "غَايَةٌ"],
            [
                ("Bilde „schwächer als“ (ضَعِيف):", "اخْتَرِ اسْمَ التَّفْضِيلِ:", "الحِمَارُ ______ مِنْ أَنْ يَحْمِلَ الاثْنَيْنِ.", ["أَضْعَفُ", "ضَعِيفٌ", "ضَعِيفَةٌ"], 0, "ضَعِيف → Komparativ أَضْعَفُ („schwächer“).", "ضَعِيف ← أَضْعَف."),
                ("Was bedeutet «رَكِبَا مَعًا»?", "مَا مَعْنَى «رَكِبَا مَعًا»؟", "اخْتَرْ:", ["Sie beide ritten zusammen", "Er ritt allein", "Ich ritt gestern"], 0, "Alif am Verbende (ـا) ist der Dual in der Vergangenheit („sie beide“).", "أَلِفُ الِاثْنَيْنِ فِي المَاضِي."),
                ("Was drückt der Satz «إِذَا رَكِبَ جُحَا قَالَ النَّاسُ...» aus?", "مَا نَوْعُ هَذِهِ الجُمْلَةِ؟", "اخْتَرْ:", ["Bedingungssatz (Wenn …, dann …)", "Fragesatz", "Ausruf"], 0, "إِذَا + Bedingung + Folge = klassischer arabischer Bedingungssatz.", "جُمْلَةٌ شَرْطِيَّةٌ بِـ(إِذَا)."),
            ],
            [
                ("Warum kritisierten die Leute Nasreddin und seinen Sohn ständig?", "لِمَاذَا انْتَقَدَ النَّاسُ جُحَا وَابْنَهُ دَائِمًا؟", ["Weil man es nie allen Menschen gleichzeitig recht machen kann", "Weil der Markt geschlossen war", "Weil es regnete"], ["لِأَنَّ رِضَا جَمِيعِ النَّاسِ مُسْتَحِيلٌ", "لِأَنَّ السُّوقَ مُغْلَقٌ", "لِأَنَّ السَّمَاءَ تُمْطِرُ"], 0),
                ("Welchen weisen Rat gab Nasreddin seinem Sohn am Ende?", "مَا النَّصِيحَةُ الَّتِي قَدَّمَهَا جُحَا لِابْنِهِ؟", ["Tu selbstbewusst das, was richtig ist", "Bleib immer zu Hause", "Hör immer auf jeden Fremden"], ["افْعَلْ مَا تَرَاهُ صَوَابًا", "ابْقَ فِي البَيْتِ دَائِمًا", "اسْمَعْ كَلَامَ كُلِّ غَرِيبٍ"], 0),
            ],
        ),
    ],
}


def make_cloze(sentences: list[tuple[str, str, str, str]], targets: list[str]) -> list[dict]:
    exercises = []
    pool = []
    for ar, _lat, _de, _tag in sentences:
        for tok in ar.replace(".", "").replace("،", "").replace("!", "").replace("؟", "").replace(":", "").replace("«", "").replace("»", "").split():
            if len(tok) >= 3 and tok not in pool:
                pool.append(tok)

    for target in targets:
        for idx, (ar, _lat, de, _tag) in enumerate(sentences):
            if target in ar:
                blanked = ar.replace(target, "______", 1)
                distractors = [w for w in pool if w != target and w not in target][:2]
                while len(distractors) < 2:
                    fb = "جُحَا" if target != "جُحَا" else "البَيْتِ"
                    distractors.append(fb if fb not in distractors else "الحِمَارُ")
                opts = [target] + distractors[:2]
                rot = (idx + len(target)) % len(opts)
                opts = opts[rot:] + opts[:rot]
                exercises.append({
                    "sentence_ar_blank": blanked,
                    "sentence_de": de,
                    "answer": target,
                    "options": opts,
                })
                break
    return exercises


def main() -> None:
    anecdotes_out = []
    num = 1

    for unit in UNITS:
        uid = unit["id"]
        entries = RAW_ANECDOTES[uid]
        assert len(entries) == 5, f"Unit {uid} has {len(entries)} anecdotes, expected 5"
        g = unit["grammar"]
        g_examples = [
            {"ar": a, "latin": l, "de": d, "note_de": n}
            for a, l, d, n in g["examples"]
        ]
        for item in entries:
            title_ar, title_de, scene, sents, moral, cloze_targets, gram_ex, comp = item
            cloze_list = make_cloze(sents, cloze_targets)
            assert len(cloze_list) == 2, f"Cloze mismatch in {title_de}: got {len(cloze_list)}"

            gram_list = []
            for p_de, p_ar, s_ar, opts, c_idx, e_de, e_ar in gram_ex:
                gram_list.append({
                    "prompt_de": p_de,
                    "prompt_ar": p_ar,
                    "sentence_ar": s_ar,
                    "options": opts,
                    "correct_index": c_idx,
                    "explanation_de": e_de,
                    "explanation_ar": e_ar,
                })

            comp_list = []
            for q_de, q_ar, opts_de, opts_ar, c_idx in comp:
                comp_list.append({
                    "question_de": q_de,
                    "question_ar": q_ar,
                    "options_de": opts_de,
                    "options_ar": opts_ar,
                    "correct_index": c_idx,
                })

            anecdotes_out.append({
                "id": f"nasreddin_{num:02d}",
                "number": num,
                "unit_id": uid,
                "unit_number": unit["number"],
                "unit_de": unit["name_de"],
                "unit_ar": unit["name_ar"],
                "level": unit["level"],
                "scene": scene,
                "title_ar": title_ar,
                "title_de": title_de,
                "sentences": [
                    {"ar": a, "latin": l, "de": d, "grammar_tag": t}
                    for a, l, d, t in sents
                ],
                "moral": {"ar": moral[0], "latin": moral[1], "de": moral[2]},
                "grammar": {
                    "topic_de": g["topic_de"],
                    "topic_ar": g["topic_ar"],
                    "explanation_de": g["explanation_de"],
                    "explanation_ar": g["explanation_ar"],
                    "rule_de": g["rule_de"],
                    "rule_ar": g["rule_ar"],
                    "examples": g_examples,
                },
                "grammar_exercises": gram_list,
                "cloze_exercises": cloze_list,
                "comprehension": comp_list,
            })
            num += 1

    assert len(anecdotes_out) == 30, f"Expected 30 anecdotes, got {len(anecdotes_out)}"
    payload = {
        "id": "arabic-level-b-nasreddin-30",
        "title_de": "Bayan · Stufe B — Langsame Grammatik & 30 Mullah-Nasreddin-Anekdoten",
        "title_ar": "بَيَان · المُسْتَوَى ب — قَوَاعِدُ مُبَسَّطَةٌ وَ٣٠ نَادِرَةً لِجُحَا",
        "version": "6.0.0",
        "anecdotes_count": len(anecdotes_out),
        "units": [
            {
                "id": u["id"],
                "number": u["number"],
                "name_de": u["name_de"],
                "name_ar": u["name_ar"],
                "level": u["level"],
            }
            for u in UNITS
        ],
        "anecdotes": anecdotes_out,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {OUT_PATH} with {len(anecdotes_out)} Mullah Nasreddin anecdotes across {len(UNITS)} grammar units!")


if __name__ == "__main__":
    main()
