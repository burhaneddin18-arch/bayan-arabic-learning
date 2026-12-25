#!/usr/bin/env python3
"""
Builds the bilingual (German + Arabic) Level 1 Arabic learning program template JSON.
Every letter, articulation guide, vowel, word, statement, and word pair contains
both German learning explanations (for learning Arabic) and full Arabic texts.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "app" / "data"

RASTER_IMAGES = {
    "asad": "/static/media/images/asad.jpg",
    "arnab": "/static/media/images/arnab.jpg",
    "bayt": "/static/media/images/bayt.jpg",
    "bahr": "/static/media/images/bahr.jpg",
    "tuffah": "/static/media/images/tuffah.jpg",
    "jamal": "/static/media/images/jamal.jpg",
    "samaka": "/static/media/images/samaka.jpg",
    "shams": "/static/media/images/shams.jpg",
    "qamar": "/static/media/images/qamar.jpg",
    "qalam": "/static/media/images/qalam.jpg",
    "kitab": "/static/media/images/kitab.jpg",
    "miftah": "/static/media/images/miftah.jpg",
    "warda": "/static/media/images/warda.jpg",
}

RASTER_ALIASES = {
    "shams_2": "shams",
    "shams_3": "shams",
    "miftah_2": "miftah",
    "kitab_2": "kitab",
    "qalam_2": "qalam",
    "warda_2": "warda",
    "bayt_2": "bayt",
    "samak": "samaka",
}

ZONES = [
    {"id": "throat", "name_de": "Rachen & Kehle", "name_ar": "الحَلْق والحَنْجَرَة", "color": "#B45309"},
    {"id": "lips", "name_de": "Lippen", "name_ar": "الشَّفَتَان", "color": "#0F766E"},
    {"id": "tongue_tip", "name_de": "Zungenspitze & Zähne", "name_ar": "طَرَف اللِّسَان", "color": "#1D4ED8"},
    {"id": "emphatic", "name_de": "Emphatische Laute", "name_ar": "حُرُوف الإِطْبَاق", "color": "#9A3412"},
    {"id": "palate", "name_de": "Gaumen & Zungenrücken", "name_ar": "الحَنَك ووَسَط اللِّسَان", "color": "#3F6212"},
]


def make_vowels(base: str, latin_c: str) -> dict:
    if base == "ا":
        return {
            "short": [
                {"id": "fatha", "ar": "أَ", "latin": "a", "name_de": "Fatha (kurz)", "name_ar": "فَتْحَة (قصير)", "duration": "kurz"},
                {"id": "kasra", "ar": "إِ", "latin": "i", "name_de": "Kasra (kurz)", "name_ar": "كَسْرَة (قصير)", "duration": "kurz"},
                {"id": "damma", "ar": "أُ", "latin": "u", "name_de": "Damma (kurz)", "name_ar": "ضَمَّة (قصير)", "duration": "kurz"},
                {"id": "sukun", "ar": "أْ", "latin": "ʾ", "name_de": "Sukun (stumm)", "name_ar": "سُكُون (ساكن)", "duration": "stumm"},
            ],
            "long": [
                {"id": "alif", "ar": "آ", "latin": "ā", "name_de": "Maddah (lang ā)", "name_ar": "مَدّ بِالأَلِف", "duration": "lang"},
                {"id": "ya", "ar": "إِي", "latin": "ī", "name_de": "Ya-Dehnung (lang ī)", "name_ar": "مَدّ بِاليَاء", "duration": "lang"},
                {"id": "waw", "ar": "أُو", "latin": "ū", "name_de": "Waw-Dehnung (lang ū)", "name_ar": "مَدّ بِالوَاو", "duration": "lang"},
            ],
        }
    return {
        "short": [
            {"id": "fatha", "ar": f"{base}َ", "latin": f"{latin_c}a", "name_de": "Fatha (kurz)", "name_ar": "فَتْحَة (قصير)", "duration": "kurz"},
            {"id": "kasra", "ar": f"{base}ِ", "latin": f"{latin_c}i", "name_de": "Kasra (kurz)", "name_ar": "كَسْرَة (قصير)", "duration": "kurz"},
            {"id": "damma", "ar": f"{base}ُ", "latin": f"{latin_c}u", "name_de": "Damma (kurz)", "name_ar": "ضَمَّة (قصير)", "duration": "kurz"},
            {"id": "sukun", "ar": f"{base}ْ", "latin": f"{latin_c}", "name_de": "Sukun (stumm)", "name_ar": "سُكُون (ساكن)", "duration": "stumm"},
        ],
        "long": [
            {"id": "alif", "ar": f"{base}َا", "latin": f"{latin_c}ā", "name_de": "Alif-Dehnung (lang ā)", "name_ar": "مَدّ بِالأَلِف", "duration": "lang"},
            {"id": "ya", "ar": f"{base}ِي", "latin": f"{latin_c}ī", "name_de": "Ya-Dehnung (lang ī)", "name_ar": "مَدّ بِاليَاء", "duration": "lang"},
            {"id": "waw", "ar": f"{base}ُو", "latin": f"{latin_c}ū", "name_de": "Waw-Dehnung (lang ū)", "name_ar": "مَدّ بِالوَاو", "duration": "lang"},
        ],
    }


def make_forms(letter: str, connects_left: bool) -> dict:
    if connects_left:
        return {"isolated": letter, "initial": f"{letter}ـ", "medial": f"ـ{letter}ـ", "final": f"ـ{letter}"}
    return {"isolated": letter, "initial": letter, "medial": f"ـ{letter}", "final": f"ـ{letter}"}


# Compact, complete bilingual specification for all 28 Arabic letters
LETTERS_SPEC = [
    ("alif", "ا", "Alif", "أَلِف", "ʾ", "/ʔ/, /aː/", "Lektion 1 · Grundlagen", "المجموعة ١ · الأساسيات", "throat", False, False,
     "Tiefe Kehle / offener Mundraum", "أَقْصَى الحَلْق / الجَوْف",
     "Als Hamza (أ) kurzer Stimmabsatz wie vor 'Abend'; als Langvokal (ا) offenes langes 'aa'.",
     "عند نطق الهمزة نفتح الصوت بوضوح، ومع الألف الممدودة يمتد الصوت بقدر حركتين.",
     "Wie der Knacklaut vor 'Apfel' oder langes 'aa' in 'Saal'.",
     "فرّق في السمع بين الفتحة القصيرة (أَ) والمدّ الطويل (آ).", "stimmhaft", "مَجْهُور", "Dehnung", "حَرْف مَدّ",
     [
         ("asad", "initial", "kurz", "أَسَد", "اسد", "أَ · سَ · د", "asad", "Löwe", "مَلِكُ الغَابَةِ", "الأَسَدُ مَلِكُ الغَابَةِ.", "al-asadu maliku l-ghābati.", "Der Löwe ist der König des Waldes."),
         ("kitab", "medial", "lang", "كِتَاب", "كتاب", "كِ · تَا · ب", "kitāb", "Buch", "لِلقِرَاءَةِ وَالعِلْمِ", "هَذَا كِتَابٌ جَمِيلٌ.", "hādhā kitābun dschamīlun.", "Das ist ein schönes Buch."),
         ("sama", "final", "lang", "سَمَاء", "سماء", "سَ · مَا · ء", "samāʾ", "Himmel", "فَوْقَ الأَرْضِ", "السَّمَاءُ صَافِيَةٌ اليَوْمَ.", "as-samāʾu ṣāfiyatun al-yauma.", "Der Himmel ist heute klar."),
     ]),
    ("ba", "ب", "Ba", "بَاء", "b", "/b/", "Lektion 1 · Grundlagen", "المجموعة ١ · الأساسيات", "lips", False, True,
     "Beide Lippen schließen sich sanft und öffnen sich weich", "الشَّفَتَانِ بِانْطِبَاقٍ لَيِّنٍ",
     "Schließe Ober- und Unterlippe locker und lass die Stimme mitschwingen. Ein Punkt liegt unten.",
     "أَطبِق الشفتين برفق ثم افتحهما مع جهر واضح؛ للباء نقطة واحدة أسفلها.",
     "Genau wie das weiche deutsche 'B' in 'Baum'.",
     "عند سكون الباء (بْ) تظهر قلقلة خفيفة واضحة.", "stimmhaft", "مَجْهُور", "Lippenverschluss", "شَدِيد",
     [
         ("bayt", "initial", "kurz", "بَيْت", "بيت", "بَيْ · ت", "bayt", "Haus", "مَسْكَنُ العَائِلَةِ", "بَيْتُنَا دَافِئٌ وَمُشْرِقٌ.", "baytunā dāfiʾun wa-muschriqun.", "Unser Haus ist warm und sonnig."),
         ("jabal", "medial", "kurz", "جَبَل", "جبل", "جَ · بَ · ل", "dschabal", "Berg", "مُرْتَفَعٌ طَبِيعِيٌّ", "الجَبَلُ عَالٍ جِدًّا.", "al-dschabalu ʿālin dschiddan.", "Der Berg ist sehr hoch."),
         ("bab", "final", "lang", "بَاب", "باب", "بَا · ب", "bāb", "Tür", "مَدْخَلُ البَيْتِ", "افْتَحِ البَابَ مِنْ فَضْلِكَ.", "iftaḥi l-bāba min faḍlika.", "Öffne bitte die Tür."),
     ]),
    ("ta", "ت", "Ta", "تَاء", "t", "/t/", "Lektion 1 · Grundlagen", "المجموعة ١ · الأساسيات", "tongue_tip", True, True,
     "Zungenspitze hinter den oberen Schneidezähnen", "طَرَف اللِّسَانِ مَعَ أُصُولِ الثَّنَايَا",
     "Tippe mit der Zungenspitze leicht an die oberen Zähne und löse sie hell. Zwei Punkte stehen oben.",
     "اضغط بطرف اللسان على أصل الأسنان العليا وانطق صوتاً مرقّقاً؛ للتاء نقطتان فوقها.",
     "Wie das helle deutsche 'T' in 'Tasse'.",
     "حافظ على ترقيق التاء كي لا تختلط بالطاء المفخّمة.", "stimmlos", "مَهْمُوس", "Zahnverschluss", "شَدِيد مُرَقَّق",
     [
         ("tuffah", "initial", "kurz", "تُفَّاح", "تفاح", "تُفْ · فَا · ح", "tuffāḥ", "Apfel", "فَاكِهَةٌ لَذِيذَةٌ", "أُحِبُّ التُّفَّاحَ الأَحْمَرَ.", "uḥibbu t-tuffāḥa l-aḥmara.", "Ich mag rote Äpfel."),
         ("maktab", "medial", "kurz", "مَكْتَب", "مكتب", "مَكْ · تَ · ب", "maktab", "Schreibtisch", "مَكَانُ الدِّرَاسَةِ", "القَلَمُ عَلَى المَكْتَبِ.", "al-qalamu ʿalā l-maktabi.", "Der Stift liegt auf dem Schreibtisch."),
         ("bint", "final", "kurz", "بِنْت", "بنت", "بِنْ · ت", "bint", "Mädchen", "طِفْلَةٌ مُجْتَهِدَةٌ", "البِنْتُ تَقْرَأُ قِصَّةً.", "al-bintu taqraʾu qiṣṣatan.", "Das Mädchen liest eine Geschichte."),
     ]),
    ("tha", "ث", "Tha", "ثَاء", "th", "/θ/", "Lektion 1 · Grundlagen", "المجموعة ١ · الأساسيات", "tongue_tip", True, True,
     "Zungenspitze locker zwischen den Schneidezähnen", "طَرَف اللِّسَانِ مَعَ أَطْرَافِ الثَّنَايَا",
     "Schiebe die Zungenspitze minimal zwischen die Zähne und blase sanft Luft hindurch. Drei Punkte oben.",
     "أخرج طرف اللسان قليلاً بين الأسنان ودع الهواء يجري برفق؛ للثاء ثلاث نقاط.",
     "Genau wie das englische stimmlose 'th' in 'think'.",
     "أخرج طرف اللسان قليلاً حتى لا يتحوّل الصوت إلى سين.", "stimmlos", "مَهْمُوس", "Reibelaut", "لَثَوِيّ رِخْو",
     [
         ("thalj", "initial", "kurz", "ثَلْج", "ثلج", "ثَلْ · ج", "thaldsch", "Schnee", "فِي الشِّتَاءِ", "الثَّلْجُ أَبْيَضُ وَبَارِدٌ.", "ath-thaldschu abyaḍu wa-bāridun.", "Der Schnee ist weiß und kalt."),
         ("mathal", "medial", "kurz", "مَثَل", "مثل", "مَ · ثَ · ل", "mathal", "Sprichwort", "حِكْمَةٌ مَأْثُورَةٌ", "هَذَا مَثَلٌ حَكِيمٌ.", "hādhā mathalun ḥakīmun.", "Das ist ein weises Sprichwort."),
         ("hadith", "final", "lang", "حَدِيث", "حديث", "حَ · دِي · ث", "ḥadīth", "Gespräch", "حِوَارٌ وَكَلَامٌ", "كَانَ الحَدِيثُ مُفِيدًا.", "kāna l-ḥadīthu mufīdan.", "Das Gespräch war hilfreich."),
     ]),
    ("jim", "ج", "Dschim", "جِيم", "dsch", "/dʒ/", "Lektion 2 · Rachen & Gaumen", "المجموعة ٢ · الحنك والحلق", "palate", False, True,
     "Zungenmitte am harten Gaumen", "وَسَط اللِّسَانِ مَعَ الحَنَكِ الأَعْلَى",
     "Drücke den mittleren Zungenrücken an den harten Gaumen und löse ihn stimmhaft. Ein Punkt sitzt in der Mitte.",
     "ارفع وسط اللسان نحو الحنك الأعلى وانطق صوتاً مجهوراً واضحاً.",
     "Wie 'Dsch' in 'Dschungel'.",
     "انطق الجيم الفصيحة بوضوح من وسط اللسان كما في «جَمَل».", "stimmhaft", "مَجْهُور", "Gaumenlaut", "شَدِيد",
     [
         ("jamal", "initial", "kurz", "جَمَل", "جمل", "جَ · مَ · ل", "dschamal", "Kamel", "سَفِينَةُ الصَّحْرَاءِ", "الجَمَلُ يَسِيرُ فِي الصَّحْرَاءِ.", "al-dschamalu yasīru fī ṣ-ṣaḥrāʾi.", "Das Kamel wandert in der Wüste."),
         ("shajara", "medial", "kurz", "شَجَرَة", "شجرة", "شَ · جَ · رَ · ة", "schadschara", "Baum", "تُعْطِينَا الظِّلَّ", "الشَّجَرَةُ خَضْرَاءُ وَظَلِيلَةٌ.", "asch-schadscharatu khaḍrāʾu wa-ẓalīlatun.", "Der Baum ist grün und schattig."),
         ("burj", "final", "kurz", "بُرْج", "برج", "بُرْ · ج", "burdsch", "Turm", "بِنَاءٌ مُرْتَفِعٌ", "البُرْجُ يُطِلُّ عَلَى البَحْرِ.", "al-burdschu yuṭillu ʿalā l-baḥri.", "Der Turm blickt auf das Meer."),
     ]),
    ("ha_emph", "ح", "Ha (tief)", "حَاء", "ḥ", "/ħ/", "Lektion 2 · Rachen & Gaumen", "المجموعة ٢ · الحنك والحلق", "throat", False, True,
     "Mittlerer Rachen – warmer, klarer Hauch ohne Kratzen", "وَسَط الحَلْقِ",
     "Verenge den mittleren Rachen sanft und hauche kräftig wie beim Anhauchen einer Brille – ohne Kratzen.",
     "ضَيِّق وسط الحلق بلطف وأخرج نَفَساً دافئاً صافياً بلا خشخشة.",
     "Wie warmes Anhauchen einer kalten Glasscheibe.",
     "فرّق بين الحاء الصافية (حَ) والخاء الاحتكاكية (خَ).", "stimmlos", "مَهْمُوس", "Rachen-Hauch", "حَلْقِيّ رِخْو",
     [
         ("hadiqa", "initial", "lang", "حَدِيقَة", "حديقة", "حَ · دِي · قَ · ة", "ḥadīqa", "Garten", "مَكَانُ الأَزْهَارِ", "نَجْلِسُ فِي الحَدِيقَةِ.", "nadschlisu fī l-ḥadīqati.", "Wir sitzen im Garten."),
         ("bahr", "medial", "kurz", "بَحْر", "بحر", "بَحْ · ر", "baḥr", "Meer", "مِيَاهٌ وَاسِعَةٌ", "البَحْرُ هَادِئٌ وَأَزْرَقُ.", "al-baḥru hādiʾun wa-azraqu.", "Das Meer ist ruhig und blau."),
         ("miftah", "final", "lang", "مِفْتَاح", "مفتاح", "مِفْ · تَا · ح", "miftāḥ", "Schlüssel", "نَفْتَحُ بِهِ البَابَ", "هَذَا مِفْتَاحُ البَيْتِ.", "hādhā miftāḥu l-bayti.", "Das ist der Hausschlüssel."),
     ]),
    ("kha", "خ", "Cha", "خَاء", "kh", "/x/", "Lektion 2 · Rachen & Gaumen", "المجموعة ٢ · الحنك والحلق", "throat", False, True,
     "Oberer Rachen / weicher Gaumen – kräftiger Reibelaut", "أَدْنَى الحَلْقِ",
     "Hebe den hinteren Zungenrücken Richtung Zäpfchen und lass Luft mit deutlicher Reibung vorbeiströmen.",
     "قرّب أقصى اللسان من أعلى الحلق ودع الهواء يمرّ باحتكاكٍ واضح.",
     "Genau wie das 'ch' in 'Bach' oder 'Nacht'.",
     "حافظ على سلاسة الصوت من دون مبالغة في الخشخشة.", "stimmlos", "مَهْمُوس", "Reibelaut", "حَلْقِيّ مُسْتَعْلٍ",
     [
         ("khubz", "initial", "kurz", "خُبْز", "خبز", "خُبْ · ز", "khubz", "Brot", "طَعَامٌ يَوْمِيٌّ", "الخُبْزُ طَازَجٌ وَسَاخِنٌ.", "al-khubzu ṭāzadschun wa-sākhinun.", "Das Brot ist frisch und warm."),
         ("nakhla", "medial", "kurz", "نَخْلَة", "نخلة", "نَخْ · لَ · ة", "nakhla", "Palme", "تُثْمِرُ التَّمْرَ", "النَّخْلَةُ تُثْمِرُ تَمْرًا.", "an-nakhlatau tuthmiru tamran.", "Die Palme trägt Datteln."),
         ("matbakh", "final", "kurz", "مَطْبَخ", "مطبخ", "مَطْ · بَ · خ", "maṭbakh", "Küche", "مَكَانُ الطَّبْخِ", "نُعِدُّ الشَّايَ فِي المَطْبَخِ.", "nuʿiddu sch-schāya fī l-maṭbakhi.", "Wir bereiten Tee in der Küche zu."),
     ]),
    ("dal", "د", "Dal", "دَال", "d", "/d/", "Lektion 3 · Zungenspitze", "المجموعة ٣ · طرف اللسان", "tongue_tip", True, False,
     "Zungenspitze hinter den oberen Schneidezähnen", "طَرَف اللِّسَانِ مَعَ أُصُولِ الثَّنَايَا",
     "Setze die Zungenspitze an die oberen Zähne und gib Stimme dazu. Verbindet nicht nach links.",
     "ضع طرف اللسان على أصل الأسنان العليا بصوت مجهور ومرقّق؛ لا تتّصل بما بعدها.",
     "Wie das deutsche 'D' in 'Dach'.",
     "تَذكّر أن الدال تتّصل بما قبلها فقط.", "stimmhaft", "مَجْهُور", "Zahnverschluss", "شَدِيد مُرَقَّق",
     [
         ("dars", "initial", "kurz", "دَرْس", "درس", "دَرْ · س", "dars", "Lektion", "تَعَلُّمٌ وَمَعْرِفَةٌ", "الدَّرْسُ الأَوَّلُ سَهْلٌ.", "ad-darsu l-awwalu sahlun.", "Die erste Lektion ist leicht."),
         ("madrasa", "medial", "kurz", "مَدْرَسَة", "مدرسة", "مَدْ · رَ · سَ · ة", "madrasa", "Schule", "بَيْتُ العِلْمِ", "أَذْهَبُ إِلَى المَدْرَسَةِ صَبَاحًا.", "adhhabu ilā l-madrasati ṣabāḥan.", "Ich gehe morgens in die Schule."),
         ("yad", "final", "kurz", "يَد", "يد", "يَ · د", "yad", "Hand", "نَكْتُبُ بِهَا", "نَكْتُبُ بِاليَدِ اليُمْنَى.", "naktubu bi-l-yadi l-yumnā.", "Wir schreiben mit der rechten Hand."),
     ]),
    ("dhal", "ذ", "Dhal", "ذَال", "dh", "/ð/", "Lektion 3 · Zungenspitze", "المجموعة ٣ · طرف اللسان", "tongue_tip", True, False,
     "Zungenspitze weich zwischen den Zähnen – stimmhaft", "طَرَف اللِّسَانِ مَعَ أَطْرَافِ الثَّنَايَا",
     "Zungenspitze wie bei Tha (ث) zwischen den Zähnen, aber diesmal schwingt die Stimme mit.",
     "أخرج طرف اللسان قليلاً بين الأسنان مع جهرٍ واضح؛ للذال نقطة فوقها.",
     "Wie das stimmhafte englische 'th' in 'this' oder 'brother'.",
     "الذال هي المقابل المجهور للثاء (ث).", "stimmhaft", "مَجْهُور", "Reibelaut", "لَثَوِيّ رِخْو",
     [
         ("dhahab", "initial", "kurz", "ذَهَب", "ذهب", "ذَ · هَ · ب", "dhahab", "Gold", "مَعْدِنٌ ثَمِينٌ", "الخَاتَمُ مِنَ الذَّهَبِ.", "al-khātamu mina dh-dhahabi.", "Der Ring ist aus Gold."),
         ("hadha", "medial", "lang", "هَذَا", "هذا", "هَـا · ذَا", "hādhā", "Dieser / Das", "اسْمُ إِشَارَةٍ", "هَذَا صَدِيقِي الجَدِيدُ.", "hādhā ṣadīqī l-dschadīdu.", "Das ist mein neuer Freund."),
         ("ustadh", "final", "lang", "أُسْتَاذ", "أستاذ", "أُسْ · تَا · ذ", "ustādh", "Lehrer", "مُعَلِّمُ الصَّفِّ", "الأُسْتَاذُ يَشْرَحُ الحُرُوفَ.", "al-ustādhu yaschraḥu l-ḥurūfa.", "Der Lehrer erklärt die Buchstaben."),
     ]),
    ("ra", "ر", "Ra", "رَاء", "r", "/r/", "Lektion 3 · Zungenspitze", "المجموعة ٣ · طرف اللسان", "tongue_tip", True, False,
     "Zungenspitze tippt federnd gegen den Zahndamm", "طَرَف اللِّسَانِ مَعَ اللِّثَةِ",
     "Ein kurzes, gerolltes Zungenspitzen-R (nicht im Rachen). Mit Fatha/Damma voller, mit Kasra heller.",
     "تلمس ذروة اللسان اللثة العليا لمسةً خفيفة؛ تفخّم مع الفتح والضم وترقّق مع الكسر.",
     "Wie das gerollte Zungenspitzen-R im Österreichischen, Bayerischen oder Italienischen.",
     "قارن بين الراء المفخّمة والراء المرقّقة مع الكسرة.", "stimmhaft", "مَجْهُور", "Vibrant", "بَيْنِيّ",
     [
         ("rumman", "initial", "lang", "رُمَّان", "رمان", "رُمْ · مَا · ن", "rummān", "Granatapfel", "فَاكِهَةٌ حَمْرَاءُ", "الرُّمَّانُ فَاكِهَةٌ لَذِيذَةٌ.", "ar-rummānu fākihatun ladhīdhatun.", "Der Granatapfel ist köstlich."),
         ("warda", "medial", "kurz", "وَرْدَة", "وردة", "وَرْ · دَ · ة", "warda", "Rose", "زَهْرَةٌ عَطِرَةٌ", "الوَرْدَةُ عِطْرُهَا جَمِيلٌ.", "al-wardatu ʿiṭruhā dschamīlun.", "Die Rose duftet wunderbar."),
         ("qamar", "final", "kurz", "قَمَر", "قمر", "قَ · مَ · ر", "qamar", "Mond", "نُورُ اللَّيْلِ", "القَمَرُ يُضِيءُ اللَّيْلَ.", "al-qamaru yuḍīʾu l-layla.", "Der Mond erhellt die Nacht."),
     ]),
    ("zay", "ز", "Zay", "زَاي", "z", "/z/", "Lektion 3 · Zungenspitze", "المجموعة ٣ · طرف اللسان", "tongue_tip", True, False,
     "Zungenspitze nahe den unteren Zähnen – summendes S", "طَرَف اللِّسَانِ مَعَ الثَّنَايَا السُّفْلَى",
     "Lass die Luft summend wie eine Biene durch die Zähne strömen – niemals wie deutsches 'ts'!",
     "أَطلق صوت صفيرٍ مجهورٍ رنّان مع بقاء اللسان داخل الأسنان.",
     "Wie das weiche, summende deutsche 'S' in 'Sonne' oder 'Rose'.",
     "يبقى اللسان داخل الأسنان عند نطق الزاي.", "stimmhaft", "مَجْهُور", "Zischlaut", "صَفِير رِخْو",
     [
         ("zaytun", "initial", "lang", "زَيْتُون", "زيتون", "زَيْ · تُو · ن", "zaytūn", "Oliven", "شَجَرَةٌ مُبَارَكَةٌ", "شَجَرَةُ الزَّيْتُونِ مُبَارَكَةٌ.", "schadscharatu z-zaytūni mubārakatun.", "Der Olivenbaum ist gesegnet."),
         ("manzil", "medial", "kurz", "مَنْزِل", "منزل", "مَنْ · زِ · ل", "manzil", "Wohnhaus", "بَيْتٌ هَادِئٌ", "المَنْزِلُ قَرِيبٌ مِنَ النَّهْرِ.", "al-manzilu qarībun mina n-nahri.", "Das Haus liegt nahe am Fluss."),
         ("aruzz", "final", "kurz", "أَرُزّ", "أرز", "أَ · رُزْ · ز", "aruzz", "Reis", "طَبَقٌ شَهِيٌّ", "نَطْبُخُ الأَرُزَّ لِلغَدَاءِ.", "naṭbukhu l-aruzza li-l-ghadāʾi.", "Wir kochen Reis zum Mittagessen."),
     ]),
    ("sin", "س", "Sin", "سِين", "s", "/s/", "Lektion 3 · Zungenspitze", "المجموعة ٣ · طرف اللسان", "tongue_tip", True, True,
     "Zungenspitze locker hinter den Zähnen – helles S", "طَرَف اللِّسَانِ مَعَ الثَّنَايَا السُّفْلَى",
     "Ein klares, helles, stimmloses 'ss'. Die Zunge bleibt flach und entspannt (im Kontrast zu ص).",
     "دع الهواء يجري بسلاسة وصفيرٍ مرقّق بين الأسنان مع انبساط اللسان.",
     "Wie das scharfe 'ss' in 'Wasser'.",
     "ابتسم قليلاً عند نطق السين لتمييزها عن الصاد المفخّمة.", "stimmlos", "مَهْمُوس", "Zischlaut", "صَفِير رِخْو",
     [
         ("samaka", "initial", "kurz", "سَمَكَة", "سمكة", "سَ · مَ · كَ · ة", "samaka", "Fisch", "تَعِيشُ فِي المَاءِ", "السَّمَكَةُ تَسْبَحُ فِي المَاءِ.", "as-samakatu tasbaḥu fī l-māʾi.", "Der Fisch schwimmt im Wasser."),
         ("masjid", "medial", "kurz", "مَسْجِد", "مسجد", "مَسْ · جِ · د", "masdschid", "Moschee", "مَكَانُ السَّكِينَةِ", "المَسْجِدُ هَادِئٌ وَوَاسِعٌ.", "al-masdschidu hādiʾun wa-wāsiʿun.", "Die Moschee ist ruhig und weit."),
         ("shams", "final", "kurz", "شَمْس", "شمس", "شَمْ · س", "schams", "Sonne", "نُورُ النَّهَارِ", "الشَّمْسُ تُشْرِقُ كُلَّ صَبَاحٍ.", "asch-schamsu tuschriqu kulla ṣabāḥin.", "Die Sonne geht jeden Morgen auf."),
     ]),
    ("shin", "ش", "Schin", "شِين", "sch", "/ʃ/", "Lektion 3 · Zungenspitze", "المجموعة ٣ · طرف اللسان", "palate", True, True,
     "Zungenmitte wölbt sich leicht zum vorderen Gaumen", "وَسَط اللِّسَانِ مَعَ الحَنَكِ",
     "Runde die Lippen sanft nach vorn und lass einen breiten 'Sch'-Luftstrom ausströmen. Drei Punkte oben.",
     "ارفع وسط اللسان قليلاً ودع الهواء ينتشر داخل الفم بصفة التّفشّي.",
     "Genau wie das deutsche 'Sch' in 'Schule'.",
     "اشعر بانتشار الهواء العذب داخل الفم عند نطق الشين.", "stimmlos", "مَهْمُوس", "Zischlaut", "تَفَشٍّ رِخْو",
     [
         ("shams_2", "initial", "kurz", "شَمْس", "شمس", "شَمْ · س", "schams", "Sonne", "مَصْدَرُ الدِّفْءِ", "الشَّمْسُ تَمْنَحُنَا الدِّفْءَ.", "asch-schamsu tamnaḥunā d-difʾa.", "Die Sonne schenkt uns Wärme."),
         ("mishmish", "medial", "kurz", "مِشْمِش", "مشمش", "مِشْ · مِ · ش", "mischmisch", "Aprikose", "فَاكِهَةُ الصَّيْفِ", "المِشْمِشُ حُلْوٌ فِي الصَّيْفِ.", "al-mischmischu ḥulwun fī ṣ-ṣayfi.", "Aprikosen sind im Sommer süß."),
         ("farash", "final", "lang", "فَرَاش", "فراش", "فَ · رَا · ش", "farāsch", "Schmetterlinge", "أَجْنِحَةٌ مُلَوَّنَةٌ", "الفَرَاشُ يَطِيرُ فَوْقَ الزُّهُورِ.", "al-farāschu yaṭīru fauqa z-zuhūri.", "Schmetterlinge fliegen über Blumen."),
     ]),
    ("sad", "ص", "Sad (emph.)", "صَاد", "ṣ", "/sˤ/", "Lektion 4 · Emphatische Laute", "المجموعة ٤ · حروف الإطباق", "emphatic", True, True,
     "Zungenspitze wie S + hinterer Zungenrücken hoch", "طَرَف اللِّسَانِ مَعَ الإِطْبَاقِ",
     "Sprich ein scharfes 'ss', während sich der hintere Zungenrücken zum weichen Gaumen hebt – dunkler, voller Klang.",
     "انطق الصفير مع رفع أقصى اللسان نحو الحنك الأعلى فيصدر صوتٌ مفخّمٌ ممتلئ.",
     "Ein tiefes, dunkles 'S' mit großem Klangraum im Mund.",
     "قارن بين «سَارَ» و«صَارَ» لتلمس أثر الإطباق فوراً.", "emphatisch", "مُفَخَّم مَهْمُوس", "Emph. Zischlaut", "رِخْو مُطْبَق",
     [
         ("sabah", "initial", "lang", "صَبَاح", "صباح", "صَ · بَا · ح", "ṣabāḥ", "Morgen", "بِدَايَةُ اليَوْمِ", "صَبَاحُ الخَيْرِ يَا صَدِيقِي!", "ṣabāḥu l-khairi yā ṣadīqī!", "Guten Morgen, mein Freund!"),
         ("asfur", "medial", "lang", "عُصْفُور", "عصفور", "عُصْ · فُو · ر", "ʿuṣfūr", "Vogel", "طَائِرٌ مُغَرِّدٌ", "العُصْفُورُ يُغَرِّدُ عَلَى الغُصْنِ.", "al-ʿuṣfūru yugharridu ʿalā l-ghuṣni.", "Der Vogel zwitschert auf dem Ast."),
         ("qafas", "final", "kurz", "قَفَص", "قفص", "قَ · فَ · ص", "qafaṣ", "Käfig", "مَسْكَنُ الطَّيْرِ", "فَتَحْنَا القَفَصَ لِيَطِيرَ الطَّيْرُ.", "fataḥnā l-qafaṣa li-yaṭīra ṭ-ṭairu.", "Wir öffneten den Käfig für den Vogel."),
     ]),
    ("dad", "ض", "Dad (emph.)", "ضَاد", "ḍ", "/dˤ/", "Lektion 4 · Emphatische Laute", "المجموعة ٤ · حروف الإطباق", "emphatic", True, True,
     "Seitlicher Zungenrand an die oberen Backenzähne", "حَافَة اللِّسَانِ مَعَ الأَضْرَاسِ العُلْيَا",
     "Drücke die Zunge breit gegen die oberen Backenzähne für ein tiefes, volles 'D'. Das Arabische heißt 'Sprache des Dad'.",
     "ألصق حافة اللسان بالأضراس العلوية مع تفخيم وجهر واستطالة خفيفة.",
     "Ein kraftvolles, dunkles 'D' tief im Mundraum.",
     "تدرّب على التمييز بين الدال المرقّقة والضاد المفخّمة.", "emphatisch", "مُفَخَّم مَجْهُور", "Emph. Verschluss", "اسْتِطَالَة",
     [
         ("difda", "initial", "kurz", "ضِفْدَع", "ضفدع", "ضِفْ · دَ · ع", "ḍifdaʿ", "Frosch", "يَعِيشُ قُرْبَ المَاءِ", "الضِّفْدَعُ يَقْفِزُ قُرْبَ البِرْكَةِ.", "aḍ-ḍifdaʿu yaqfizu qurba l-birkati.", "Der Frosch hüpft am Teich."),
         ("akhdar", "medial", "kurz", "أَخْضَر", "أخضر", "أَخْ · ضَ · ر", "akhḍar", "Grün", "لَوْنُ الطَّبِيعَةِ", "العُشْبُ أَخْضَرُ بَعْدَ المَطَرِ.", "al-ʿuschbu akhḍaru baʿda l-maṭari.", "Das Gras ist grün nach dem Regen."),
         ("ard", "final", "kurz", "أَرْض", "أرض", "أَرْ · ض", "arḍ", "Erde", "كَوْكَبُنَا الجَمِيلُ", "الأَرْضُ تَدُورُ حَوْلَ الشَّمْسِ.", "al-arḍu tadūru ḥaula sch-schamsi.", "Die Erde dreht sich um die Sonne."),
     ]),
    ("ta_emph", "ط", "Ta (emph.)", "طَاء", "ṭ", "/tˤ/", "Lektion 4 · Emphatische Laute", "المجموعة ٤ · حروف الإطباق", "emphatic", True, True,
     "Zungenspitze am Zahndamm + Zungenrücken hoch", "طَرَف اللِّسَانِ مَعَ الإِطْبَاقِ",
     "Ein kräftiges, unbehauchtes 'T' mit tiefem Resonanzraum – der folgende Vokal klingt voll und dunkel.",
     "أَطبِق طرف اللسان بقوّة عند أصل الأسنان العليا وارفع أقصى اللسان من دون همس.",
     "Dunkles, kräftiges 'T' ohne Hauch (Kontrast zu ت).",
     "استمع إلى الفرق الواضح بين «تِين» و«طِين».", "emphatisch", "مُفَخَّم مَجْهُور", "Emph. Verschluss", "شَدِيد مُطْبَق",
     [
         ("tair", "initial", "lang", "طَائِر", "طائر", "طَا · ئِ · ر", "ṭāʾir", "Vogel", "يُحَلِّقُ فِي الجَوِّ", "الطَّائِرُ يُحَلِّقُ فِي السَّمَاءِ.", "aṭ-ṭāʾiru yuḥalliqu fī s-samāʾi.", "Der Vogel kreist am Himmel."),
         ("matar", "medial", "kurz", "مَطَر", "مطر", "مَ · طَ · ر", "maṭar", "Regen", "غَيْثُ السَّمَاءِ", "المَطَرُ يَرْوِي الأَشْجَارَ.", "al-maṭaru yarwī l-aschdschāra.", "Der Regen bewässert die Bäume."),
         ("qitt", "final", "kurz", "قِطّ", "قط", "قِطْ · ط", "qiṭṭ", "Katze", "حَيَوَانٌ أَلِيفٌ", "القِطُّ يَنَامُ فِي الشَّمْسِ.", "al-qiṭṭu yanāmu fī sch-schamsi.", "Die Katze schläft in der Sonne."),
     ]),
    ("za_emph", "ظ", "Za (emph.)", "ظَاء", "ẓ", "/ðˤ/", "Lektion 4 · Emphatische Laute", "المجموعة ٤ · حروف الإطباق", "emphatic", True, True,
     "Zungenspitze zwischen den Zähnen + Emphase", "أَطْرَاف الثَّنَايَا مَعَ الإِطْبَاقِ",
     "Beginne wie beim stimmhaften englischen 'th' (ذ) und hebe gleichzeitig den hinteren Zungenrücken.",
     "أَخرِج طرف اللسان قليلاً بين الأسنان مع رفع أقصى اللسان لتفخيم الصوت.",
     "Tiefes, emphatisches stimmhaftes 'th'.",
     "الظاء هي النسخة المفخّمة من الذال (ذَ ← ظَ).", "emphatisch", "مُفَخَّم مَجْهُور", "Emph. Reibelaut", "رِخْو مُطْبَق",
     [
         ("zill", "initial", "kurz", "ظِلّ", "ظل", "ظِلْ · ل", "ẓill", "Schatten", "يَحْمِينَا مِنَ الحَرِّ", "نَسْتَرِيحُ تَحْتَ الظِّلِّ.", "nastarīḥu taḥta ẓ-ẓilli.", "Wir ruhen im Schatten aus."),
         ("nazara", "medial", "kurz", "نَظَرَ", "نظر", "نَ · ظَ · رَ", "naẓara", "schauen", "شَاهَدَ وَتَأَمَّلَ", "نَظَرَ الوَلَدُ إِلَى النُّجُومِ.", "naẓara l-waladu ilā n-nudschūmi.", "Der Junge schaute zu den Sternen."),
         ("hifz", "final", "kurz", "حِفْظ", "حفظ", "حِفْ · ظ", "ḥifẓ", "Merken", "تَثْبِيتُ التَّعَلُّمِ", "التَّكْرَارُ يُسَاعِدُ عَلَى الحِفْظِ.", "at-takrāru yusāʿidu ʿalā l-ḥifẓi.", "Wiederholung hilft beim Merken."),
     ]),
    ("ayn", "ع", "Ayn", "عَيْن", "ʿ", "/ʕ/", "Lektion 2 · Rachen & Gaumen", "المجموعة ٢ · الحنك والحلق", "throat", False, True,
     "Mittlerer Rachen – stimmhafter Resonanzlaut", "وَسَط الحَلْقِ",
     "Das stimmhafte Gegenstück zu ح: Ziehe den mittleren Rachen leicht zusammen und lass die Stimme warm vibrieren.",
     "ضَيِّق وسط الحلق بلطف وأَطلق صوتاً دافئاً عميقاً متوسّط الجريان.",
     "Klingt wie ein warmes, resonantes 'a' aus dem tiefen Rachen.",
     "تمرّن على نطق «عَ · عِ · عُ» و«عَا · عِي · عُو» بهدوء.", "stimmhaft", "مَجْهُور", "Rachen-Enge", "بَيْنِيّ حَلْقِيّ",
     [
         ("inab", "initial", "kurz", "عِنَب", "عنب", "عِ · نَ · ب", "ʿinab", "Trauben", "عَنَاقِيدُ حُلْوَةٌ", "العِنَبُ طَازَجٌ وَحُلْوٌ.", "al-ʿinabu ṭāzadschun wa-ḥulwun.", "Die Trauben sind frisch und süß."),
         ("saa", "medial", "lang", "سَاعَة", "ساعة", "سَا · عَ · ة", "sāʿa", "Uhr / Stunde", "لِقِيَاسِ الوَقْتِ", "السَّاعَةُ تُشِيرُ إِلَى الثَّامِنَةِ.", "as-sāʿatu tuschīru ilā th-thāminati.", "Die Uhr zeigt acht Uhr an."),
         ("rabi", "final", "lang", "رَبِيع", "ربيع", "رَ · بِي · ع", "rabīʿ", "Frühling", "فَصْلُ الأَزْهَارِ", "تَتَفَتَّحُ الأَزْهَارُ فِي الرَّبِيعِ.", "tatafattaḥu l-azhāru fī r-rabīʿi.", "Im Frühling blühen die Blumen."),
     ]),
    ("ghayn", "غ", "Ghayn", "غَيْن", "gh", "/ɣ/", "Lektion 2 · Rachen & Gaumen", "المجموعة ٢ · الحنك والحلق", "throat", False, True,
     "Oberer Rachen – weiches, stimmhaftes Rachen-R", "أَدْنَى الحَلْقِ",
     "Wie ein sehr weiches norddeutsches oder französisches Rachen-R am weichen Gaumen. Ein Punkt steht oben.",
     "تخرج من مخرج الخاء ولكن بصوتٍ مجهورٍ رقيقِ الاهتزاز عند أعلى الحلق.",
     "Sehr ähnlich dem weichen deutschen Rachen-'R' in 'Regen'.",
     "أرخِ الحلق قليلاً ليخرج صوت الغين سلساً.", "stimmhaft", "مَجْهُور مُفَخَّم", "Gaumen-Reibelaut", "رِخْو حَلْقِيّ",
     [
         ("ghaym", "initial", "kurz", "غَيْم", "غيم", "غَيْ · م", "ghaym", "Wolke", "سَحَابٌ أَبْيَضُ", "الغَيْمُ الأَبْيَضُ يَسِيرُ بِبُطْءٍ.", "al-ghaymu l-abyaḍu yasīru bi-buṭʾin.", "Die weiße Wolke zieht langsam."),
         ("lugha", "medial", "kurz", "لُغَة", "لغة", "لُ · غَ · ة", "lugha", "Sprache", "وَسِيلَةُ التَّوَاصُلِ", "اللُّغَةُ العَرَبِيَّةُ غَنِيَّةٌ وَجَمِيلَةٌ.", "al-lughatu l-ʿarabiyyatu ghaniyyatun wa-dschamīlatun.", "Die arabische Sprache ist reich und schön."),
         ("farigh", "final", "lang", "فَارِغ", "فارغ", "فَا · رِ · غ", "fārigh", "leer", "لَيْسَ فِيهِ شَيْءٌ", "الكُوبُ فَارِغٌ الآنَ.", "al-kūbu fārighun al-āna.", "Die Tasse ist jetzt leer."),
     ]),
    ("fa", "ف", "Fa", "فَاء", "f", "/f/", "Lektion 5 · Lippen & Gaumen", "المجموعة ٥ · الشفتان والحنك", "lips", False, True,
     "Obere Schneidezähne auf der Unterlippe", "بَطْنُ الشَّفَةِ السُّفْلَى مَعَ الثَّنَايَا",
     "Setze die oberen Zähne locker auf die Unterlippe und lass die Luft sanft ausströmen. Ein Punkt oben.",
     "لامس بأطراف الأسنان العلوية باطن الشفة السفلى ودع الهواء ينساب بسلاسة.",
     "Genau wie das deutsche 'F' in 'Fenster'.",
     "ميّز شكل الفاء (نقطة واحدة) عن القاف (نقطتان).", "stimmlos", "مَهْمُوس", "Lippen-Zahn-Laut", "شَفَوِيّ رِخْو",
     [
         ("fil", "initial", "lang", "فِيل", "فيل", "فِي · ل", "fīl", "Elefant", "حَيَوَانٌ كَبِيرٌ", "الفِيلُ حَيَوَانٌ قَوِيٌّ وَلَطِيفٌ.", "al-fīlu ḥayawānun qawiyyun wa-laṭīfun.", "Der Elefant ist stark und sanft."),
         ("miftah_2", "medial", "lang", "مِفْتَاح", "مفتاح", "مِفْ · تَا · ح", "miftāḥ", "Schlüssel", "مِفْتَاحٌ نُحَاسِيٌّ", "المِفْتَاحُ الذَّهَبِيُّ عَلَى الطَّاوِلَةِ.", "al-miftāḥu dh-dhahabiyyu ʿalā ṭ-ṭāwilati.", "Der goldene Schlüssel liegt auf dem Tisch."),
         ("sayf", "final", "kurz", "صَيْف", "صيف", "صَيْ · ف", "ṣayf", "Sommer", "فَصْلُ الشَّمْسِ", "فِي الصَّيْفِ نَسْبَحُ فِي البَحْرِ.", "fī ṣ-ṣayfi nasbaḥu fī l-baḥri.", "Im Sommer schwimmen wir im Meer."),
     ]),
    ("qaf", "ق", "Qaf", "قَاف", "q", "/q/", "Lektion 5 · Lippen & Gaumen", "المجموعة ٥ · الشفتان والحنك", "palate", False, True,
     "Hinterster Zungenrücken am Gaumenzäpfchen", "أَقْصَى اللِّسَانِ مَعَ اللَّهَاةِ",
     "Ein tiefes, dunkles 'K' ganz hinten am Zäpfchen – viel tiefer als deutsches 'K'. Zwei Punkte oben.",
     "ارفع أقصى اللسان إلى عمق الحنك اللين عند اللهاة وأطلق صوتاً قوياً مفخّماً.",
     "Wie ein sehr tiefes, dunkles 'K' ganz hinten im Rachen.",
     "درّب أذنك على الفرق بين «قَلْب» و«كَلْب».", "tief · kräftig", "مَجْهُور مُفَخَّم", "Uvular-Verschluss", "شَدِيد",
     [
         ("qalam", "initial", "kurz", "قَلَم", "قلم", "قَ · لَ · م", "qalam", "Stift / Rohrfeder", "أَدَاةُ الكِتَابَةِ", "أَكْتُبُ الحَرْفَ بِالقَلَمِ.", "aktubu l-ḥarfa bi-l-qalami.", "Ich schreibe den Buchstaben mit dem Stift."),
         ("baqara", "medial", "kurz", "بَقَرَة", "بقرة", "بَ · قَ · رَ · ة", "baqara", "Kuh", "تُعْطِينَا الحَلِيبَ", "البَقَرَةُ تَرْعَى فِي المَرْجِ.", "al-baqaratu tarʿā fī l-mardschi.", "Die Kuh grast auf der Wiese."),
         ("tariq", "final", "lang", "طَرِيق", "طريق", "طَ · رِي · ق", "ṭarīq", "Weg", "مَسَارُ السَّفَرِ", "الطَّرِيقُ إِلَى القَرْيَةِ جَمِيلٌ.", "aṭ-ṭarīqu ilā l-qaryati dschamīlun.", "Der Weg ins Dorf ist schön."),
     ]),
    ("kaf", "ك", "Kaf", "كَاف", "k", "/k/", "Lektion 5 · Lippen & Gaumen", "المجموعة ٥ · الشفتان والحنك", "palate", False, True,
     "Hinterer Zungenrücken am weichen Gaumen (vor Qaf)", "أَقْصَى اللِّسَانِ مَعَ الحَنَكِ",
     "Leichtes, helles 'K' weiter vorne im Mund als Qaf (ق). Am Anfang und in der Mitte ändert es seine geschwungene Form.",
     "تخرج الكاف أقرب إلى مقدّمة الفم من القاف بصوت خفيف مرقّق.",
     "Genau wie das deutsche 'K' in 'Kind'.",
     "لاحظ تحوّل رسم الكاف بين «كِتَاب» و«سَمَك».", "stimmlos", "مَهْمُوس", "Gaumenverschluss", "شَدِيد مُرَقَّق",
     [
         ("kitab_2", "initial", "lang", "كِتَاب", "كتاب", "كِ · تَا · ب", "kitāb", "Buch", "خَيْرُ جَلِيسٍ", "أَقْرَأُ كِتَابًا كُلَّ مَسَاءٍ.", "aqraʾu kitāban kulla masāʾin.", "Ich lese jeden Abend ein Buch."),
         ("maktaba", "medial", "kurz", "مَكْتَبَة", "مكتبة", "مَكْ · تَ · بَ · ة", "maktaba", "Bibliothek", "عَالَمُ الكُتُبِ", "المَكْتَبَةُ مَلِيئَةٌ بِالكُتُبِ.", "al-maktabatu malīʾatun bi-l-kutubi.", "Die Bibliothek ist voller Bücher."),
         ("samak", "final", "kurz", "سَمَك", "سمك", "سَ · مَ · ك", "samak", "Fisch(e)", "أَسْمَاكٌ مُلَوَّنَةٌ", "فِي البَحْرِ سَمَكٌ مُلَوَّنٌ.", "fī l-baḥri samakun mulawwanun.", "Im Meer gibt es bunte Fische."),
     ]),
    ("lam", "ل", "Lam", "لَام", "l", "/l/", "Lektion 5 · Lippen & Gaumen", "المجموعة ٥ · الشفتان والحنك", "tongue_tip", True, True,
     "Vorderer Zungenrand am oberen Zahndamm", "أَدْنَى حَافَةِ اللِّسَانِ مَعَ اللِّثَةِ",
     "Lege die Zungenspitze leicht an den Zahndamm und lass die Luft an den Zungenseiten vorbeiströmen.",
     "ضع مقدّمة اللسان برفق على اللثة العليا ودع الصوت ينساب بلين.",
     "Wie das helle deutsche 'L' in 'Licht'.",
     "صوتٌ سلس ورشيق يتّصل بما قبله وما بعده.", "stimmhaft", "مَجْهُور", "Seitenlaut", "بَيْنِيّ",
     [
         ("laymun", "initial", "lang", "لَيْمُون", "ليمون", "لَيْ · مُو · ن", "laymūn", "Zitrone", "ثَمَرَةٌ مُنْعِشَةٌ", "عَصِيرُ اللَّيْمُونِ مُنْعِشٌ.", "ʿaṣīru l-laymūni munʿischun.", "Zitronensaft ist erfrischend."),
         ("qalam_2", "medial", "kurz", "قَلَم", "قلم", "قَ · لَ · م", "qalam", "Stift", "قَلَمُ الخَطِّ", "القَلَمُ يَخُطُّ كَلِمَاتٍ جَمِيلَةً.", "al-qalamu yakhuṭṭu kalimātin dschamīlatan.", "Die Feder schreibt schöne Wörter."),
         ("layl", "final", "kurz", "لَيْل", "ليل", "لَيْ · ل", "layl", "Nacht", "وَقْتُ النُّجُومِ", "النُّجُومُ تَلْمَعُ فِي اللَّيْلِ.", "an-nudschūmu talmaʿu fī l-layli.", "Die Sterne funkeln in der Nacht."),
     ]),
    ("mim", "م", "Mim", "مِيم", "m", "/m/", "Lektion 5 · Lippen & Gaumen", "المجموعة ٥ · الشفتان والحنك", "lips", False, True,
     "Geschlossene Lippen + sanfter Nasenklang", "الشَّفَتَانِ مَعَ الغُنَّةِ",
     "Schließe beide Lippen entspannt und lass den summenden Ton weich durch die Nase schwingen.",
     "أطبِق الشفتين برفق ودع رنين الغنّة الهادئ يمرّ عبر الخيشوم.",
     "Genau wie das deutsche 'M' in 'Mond'.",
     "أغلق الشفتين بلطف لتخرج الميم طبيعية وجميلة.", "stimmhaft · nasal", "مَجْهُور", "Lippen-Nasal", "غُنَّة",
     [
         ("ma", "initial", "lang", "مَاء", "ماء", "مَا · ء", "māʾ", "Wasser", "سِرُّ الحَيَاةِ", "المَاءُ سِرُّ الحَيَاةِ.", "al-māʾu sirru l-ḥayāti.", "Wasser ist das Geheimnis des Lebens."),
         ("shams_3", "medial", "kurz", "شَمْس", "شمس", "شَمْ · س", "schams", "Sonne", "إِشْرَاقَةُ الصَّبَاحِ", "تُضِيءُ الشَّمْسُ الحُقُولَ.", "tuḍīʾu sch-schamsu l-ḥuqūla.", "Die Sonne erleuchtet die Felder."),
         ("nujum", "final", "lang", "نُجُوم", "نجوم", "نُ · جُو · م", "nudschūm", "Sterne", "زِينَةُ السَّمَاءِ", "تَتَلَأْلَأُ النُّجُومُ فَوْقَ الصَّحْرَاءِ.", "tatalaʾlaʾu n-nudschūmu fauqa ṣ-ṣaḥrāʾi.", "Die Sterne glitzern über der Wüste."),
     ]),
    ("nun", "ن", "Nun", "نُون", "n", "/n/", "Lektion 5 · Lippen & Gaumen", "المجموعة ٥ · الشفتان والحنك", "tongue_tip", True, True,
     "Zungenspitze am Zahndamm + feiner Nasenklang", "طَرَف اللِّسَانِ مَعَ اللِّثَةِ وَالغُنَّةِ",
     "Tippe die Zungenspitze an den oberen Zahndamm und lass die Stimme durch die Nase klingen. Ein Punkt oben.",
     "ارفع طرف اللسان نحو اللثة العليا ودع صوت الغنّة يخرج عذباً عبر الأنف.",
     "Genau wie das deutsche 'N' in 'Nacht'.",
     "اشعر باهتزاز خفيف في الخيشوم عند نطق النون.", "stimmhaft · nasal", "مَجْهُور", "Zahn-Nasal", "غُنَّة",
     [
         ("nahr", "initial", "kurz", "نَهْر", "نهر", "نَهْ · ر", "nahr", "Fluss", "مَجْرَى مَاءٍ عَذْبٍ", "النَّهْرُ يَجْرِي بَيْنَ الجِبَالِ.", "an-nahru yadschrī bayna l-dschibāli.", "Der Fluss fließt zwischen den Bergen."),
         ("arnab", "medial", "kurz", "أَرْنَب", "أرنب", "أَرْ · نَ · ب", "arnab", "Hase", "حَيَوَانٌ سَرِيعٌ", "الأَرْنَبُ يَقْفِزُ فِي الحَقْلِ.", "al-arnabu yaqfizu fī l-ḥaqli.", "Der Hase hüpft über das Feld."),
         ("tin", "final", "lang", "تِين", "تين", "تِي · ن", "tīn", "Feige", "ثَمَرَةٌ مُغَذِّيَةٌ", "التِّينُ مِنَ الفَوَاكِهِ اللَّذِيذَةِ.", "at-tīnu mina l-fawākihi l-ladhīdhati.", "Feigen gehören zu den köstlichen Früchten."),
     ]),
    ("ha", "ه", "Ha (weich)", "هَاء", "h", "/h/", "Lektion 2 · Rachen & Gaumen", "المجموعة ٢ · الحنك والحلق", "throat", False, True,
     "Tiefe Kehle / Stimmritze – sanftes Hauchen", "أَقْصَى الحَلْقِ",
     "Ganz entspannt ausatmen – auch am Wortende bleibt das arabische ه deutlich hörbar!",
     "أخرج نَفَساً خفيفاً مريحاً من عمق الحلق؛ وتبقى الهاء منطوقة في آخر الكلمة أيضاً.",
     "Wie das deutsche 'H' in 'Haus', nur immer hörbar.",
     "تَذكّر إظهار صوت الهاء في نهاية كلمات مثل «وَجْه».", "stimmlos", "مَهْمُوس", "Hauchlaut", "حَلْقِيّ رِخْو",
     [
         ("hilal", "initial", "lang", "هِلَال", "هلال", "هِ · لَا · ل", "hilāl", "Mondsichel", "أَوَّلُ الشَّهْرِ", "الهِلَالُ يَظْهَرُ فِي أَوَّلِ الشَّهْرِ.", "al-hilālu yaẓharu fī awwali sch-schahri.", "Die Mondsichel erscheint am Monatsanfang."),
         ("zahra", "medial", "kurz", "زَهْرَة", "زهرة", "زَهْ · رَ · ة", "zahra", "Blume", "نَبْتَةٌ مُزْهِرَةٌ", "الزَّهْرَةُ تَتَفَتَّحُ فِي الصَّبَاحِ.", "az-zahratu tatafattaḥu fī ṣ-ṣabāḥi.", "Die Blume öffnet sich am Morgen."),
         ("wajh", "final", "kurz", "وَجْه", "وجه", "وَجْ · ه", "wadschh", "Gesicht", "مَلَامِحُ الإِنْسَانِ", "الابْتِسَامَةُ تُنِيرُ الوَجْهَ.", "al-ibtisāmatu tunīru l-wadschha.", "Ein Lächeln erhellt das Gesicht."),
     ]),
    ("waw", "و", "Waw", "وَاو", "w", "/w/, /uː/", "Lektion 5 · Lippen & Gaumen", "المجموعة ٥ · الشفتان والحنك", "lips", False, False,
     "Beide Lippen runden sich nach vorn", "اسْتِدَارَةُ الشَّفَتَيْنِ",
     "Runde die Lippen wie beim englischen 'W'. Als Langvokal bildet و ein langes 'ū'. Verbindet nicht nach links.",
     "ضُمَّ الشفتين على هيئة دائرة صغيرة؛ تعمل حرفاً متحركاً وحرف مدّ طويل.",
     "Wie englisches 'W' in 'water' oder langes 'uh' in 'Uhr'.",
     "تأكّد من استدارة الشفتين جيداً لتخرج الواو صافية.", "stimmhaft", "مَجْهُور", "Gleitlaut / Dehnung", "حَرْف مَدّ",
     [
         ("warda_2", "initial", "kurz", "وَرْدَة", "وردة", "وَرْ · دَ · ة", "warda", "Rose", "وَرْدَةٌ شَامِيَّةٌ", "أَهْدَيْتُكَ وَرْدَةً جَمِيلَةً.", "ahdaytuka wardatan dschamīlatan.", "Ich schenke dir eine schöne Rose."),
         ("nur", "medial", "lang", "نُور", "نور", "نُو · ر", "nūr", "Licht", "ضِيَاءٌ وَإِشْرَاقٌ", "نُورُ القَمَرِ يَمْلَأُ البُسْتَانَ.", "nūru l-qamari yamlaʾu l-bustāna.", "Das Mondlicht erfüllt den Garten."),
         ("dalw", "final", "kurz", "دَلْو", "دلو", "دَلْ · و", "dalw", "Eimer", "إِنَاءٌ لِلمَاءِ", "الدَّلْوُ مَمْلُوءٌ بِالمَاءِ العَذْبِ.", "ad-dalwu mamlūʾun bi-l-māʾi l-ʿadhbi.", "Der Eimer ist mit frischem Wasser gefüllt."),
     ]),
    ("ya", "ي", "Ya", "يَاء", "y", "/j/, /iː/", "Lektion 5 · Lippen & Gaumen", "المجموعة ٥ · الشفتان والحنك", "palate", False, True,
     "Zungenmitte hebt sich nahe an den harten Gaumen", "وَسَط اللِّسَانِ مَعَ الحَنَكِ",
     "Als Konsonant weiches 'J' wie in 'ja', als Langvokal dehnt ي zu einem langen 'ī'. Zwei Punkte unten.",
     "ارفع وسط اللسان نحو الحنك الأعلى؛ تعمل حرفاً متحركاً وحرف مدّ طويل.",
     "Wie deutsches 'J' in 'Jahr' oder langes 'ie' in 'Lied'.",
     "درّب أذنك على مدّ الياء الطويل مقارنة بالكسرة القصيرة.", "stimmhaft", "مَجْهُور", "Gleitlaut / Dehnung", "حَرْف مَدّ",
     [
         ("yasmin", "initial", "lang", "يَاسَمِين", "ياسمين", "يَا · سَ · مِي · ن", "yāsamīn", "Jasmin", "زَهْرٌ أَبْيَضُ عَطِرٌ", "رَائِحَةُ اليَاسَمِينِ تَمْلَأُ الدَّارَ.", "rāʾiḥatu l-yāsamīni tamlaʾu d-dāra.", "Der Duft des Jasmins erfüllt das Haus."),
         ("bayt_2", "medial", "kurz", "بَيْت", "بيت", "بَيْ · ت", "bayt", "Haus", "بَيْتُ العَائِلَةِ", "بَيْتُ العَائِلَةِ مَلِيءٌ بِالفَرَحِ.", "baytu l-ʿāʾilati malīʾun bi-l-faraḥi.", "Das Familienhaus ist voller Freude."),
         ("kursi", "final", "lang", "كُرْسِيّ", "كرسي", "كُرْ · سِيّ", "kursī", "Stuhl", "مَقْعَدٌ مُرِيحٌ", "أَجْلِسُ عَلَى الكُرْسِيِّ لِأَدْرُسَ.", "adschlisu ʿalā l-kursiyyi li-adrusa.", "Ich setze mich auf den Stuhl zum Lernen."),
     ]),
]

WORD_PAIRS = [
    ("pair_kataba_katib", "vokal", ["ك", "ت", "ب"],
     "Kurzes Fatha (a) vs. langes Alif (ā)", "الفتحة القصيرة (كَـ) مقابل المدّ بالألف (كَا)",
     "Dehne das 'ā' in كَاتِب doppelt so lange wie das kurze 'a' in كَتَبَ.", "أَطِل صوت «كَا» في «كَاتِب» بقدر حركتين مقارنة بـ «كَتَبَ».",
     {"ar": "كَتَبَ", "latin": "kataba", "de": "er schrieb", "hint_ar": "فِعْل مَاضٍ (قصير)", "vowel": "kurz", "statement_ar": "كَتَبَ الطَّالِبُ الدَّرْسَ.", "statement_de": "Der Schüler schrieb die Lektion."},
     {"ar": "كَاتِب", "latin": "kātib", "de": "Autor / Schreiber", "hint_ar": "اسْم فَاعِل (مدّ طويل)", "vowel": "lang", "statement_ar": "هَذَا كَاتِبٌ مَشْهُورٌ.", "statement_de": "Das ist ein bekannter Autor."}),
    ("pair_darasa_daris", "vokal", ["د", "ر", "س"],
     "Kurzes 'da' vs. gedehntes 'dā'", "المقطع القصير (دَ) مقابل الممدود (دَا)",
     "Ein gedehntes Alif macht aus 'er lernte' den 'Lernenden'.", "إطالة الألف تغيّر المعنى من الفعل «دَرَسَ» إلى الشخص «دَارِس».",
     {"ar": "دَرَسَ", "latin": "darasa", "de": "er lernte", "hint_ar": "فِعْل (حركات قصيرة)", "vowel": "kurz", "statement_ar": "دَرَسَ أَحْمَدُ العَرَبِيَّةَ.", "statement_de": "Ahmad lernte Arabisch."},
     {"ar": "دَارِس", "latin": "dāris", "de": "Lernender", "hint_ar": "مُتَعَلِّم (مدّ بالألف)", "vowel": "lang", "statement_ar": "الدَّارِسُ يُتْقِنُ النُّطْقَ.", "statement_de": "Der Lernende beherrscht die Aussprache."}),
    ("pair_jamal_jamal", "vokal", ["ج", "م", "ل"],
     "Kurzes 'ma' vs. langes 'mā'", "الميم المفتوحة (مَ) مقابل الممدودة (مَا)",
     "Höre den Rhythmus: 'dscha-mal' (kurz) vs. 'dscha-māl' (gedehnt).", "استمع لإيقاع «جَمَل» القصيرة و«جَمَال» الممدودة.",
     {"ar": "جَمَل", "latin": "dschamal", "de": "Kamel", "hint_ar": "حَيَوَانُ الصَّحْرَاءِ", "vowel": "kurz", "statement_ar": "الجَمَلُ صَبُورٌ فِي السَّفَرِ.", "statement_de": "Das Kamel ist geduldig auf Reisen."},
     {"ar": "جَمَال", "latin": "dschamāl", "de": "Schönheit", "hint_ar": "الحُسْنُ وَالبَهَاءُ", "vowel": "lang", "statement_ar": "مَا أَجْمَلَ جَمَالَ الطَّبِيعَةِ!", "statement_de": "Wie wunderbar ist die Schönheit der Natur!"}),
    ("pair_barad_barid", "vokal", ["ب", "ر", "د"],
     "Kurzes 'ba' vs. langes 'bā'", "الباء القصيرة (بَ) مقابل الممدودة (بَا)",
     "Dehne das 'bā' ruhig zwei Taktschläge.", "درّب نطقك على مدّ «بَا» بهدوء ووضوح.",
     {"ar": "بَرَد", "latin": "barad", "de": "Hagel", "hint_ar": "حَبَّاتُ ثَلْجٍ صَغِيرَةٌ", "vowel": "kurz", "statement_ar": "نَزَلَ البَرَدُ فِي الشِّتَاءِ.", "statement_de": "Im Winter fiel Hagel."},
     {"ar": "بَارِد", "latin": "bārid", "de": "kalt", "hint_ar": "صِفَةٌ لِلمَاءِ أَوِ الجَوِّ", "vowel": "lang", "statement_ar": "المَاءُ بَارِدٌ وَمُنْعِشٌ.", "statement_de": "Das Wasser ist kalt und erfrischend."}),
    ("pair_malik_malik", "vokal", ["م", "ل", "ك"],
     "Kurzes 'ma' vs. langes 'mā'", "الميم القصيرة (مَ) مقابل الممدودة (مَا)",
     "'ma-lik' hat kurze Silben, 'mā-lik' dehnt die erste Silbe.", "فرّق في السمع بين «مَلِك» و«مَالِك» من خلال زمن المدّ.",
     {"ar": "مَلِك", "latin": "malik", "de": "König", "hint_ar": "حَاكِمٌ وَسُلْطَانٌ", "vowel": "kurz", "statement_ar": "الأَسَدُ مَلِكُ الغَابَةِ.", "statement_de": "Der Löwe ist der König des Waldes."},
     {"ar": "مَالِك", "latin": "mālik", "de": "Besitzer", "hint_ar": "صَاحِبُ الشَّيْءِ", "vowel": "lang", "statement_ar": "هُوَ مَالِكُ هَذِهِ المَكْتَبَةِ.", "statement_de": "Er ist der Besitzer dieser Bibliothek."}),
    ("pair_alima_alim", "vokal", ["ع", "ل", "م"],
     "Kurzes 'ʿa' vs. langes 'ʿā'", "العين القصيرة (عَ) مقابل الممدودة (عَا)",
     "Trainiert den Rachenlaut Ayn (ع) kurz und lang.", "تمرين يجمع بين مخرج العين الحلقيّ وزمن المدّ الطويل.",
     {"ar": "عَلِمَ", "latin": "ʿalima", "de": "er wusste", "hint_ar": "عَرَفَ وَأَدْرَكَ", "vowel": "kurz", "statement_ar": "عَلِمَ الحَقِيقَةَ سَرِيعًا.", "statement_de": "Er erfuhr die Wahrheit schnell."},
     {"ar": "عَالِم", "latin": "ʿālim", "de": "Gelehrter", "hint_ar": "صَاحِبُ العِلْمِ", "vowel": "lang", "statement_ar": "العَالِمُ يَبْحَثُ عَنِ المَعْرِفَةِ.", "statement_de": "Der Gelehrte sucht nach Wissen."}),
    ("pair_sin_sad", "artikulation", ["س", "ص"],
     "Helles Sin (س) vs. emphatisches Sad (ص)", "السين المرقّقة (س) مقابل الصاد المفخّمة (ص)",
     "Bei س bleibt die Zunge flach; bei ص hebt sich der Zungenrücken tief nach hinten.", "في «سَارَ» يبقى اللسان منبسطاً، وفي «صَارَ» يرتفع أقصى اللسان للتفخيم.",
     {"ar": "سَارَ", "latin": "sāra", "de": "er ging", "hint_ar": "مَشَى فِي الطَّرِيقِ", "vowel": "lang", "statement_ar": "سَارَ المُسَافِرُ عَلَى الطَّرِيقِ.", "statement_de": "Der Reisende ging den Weg entlang."},
     {"ar": "صَارَ", "latin": "ṣāra", "de": "er wurde", "hint_ar": "أَصْبَحَ وَتَحَوَّلَ", "vowel": "lang", "statement_ar": "صَارَ الطَّقْسُ دَافِئًا.", "statement_de": "Das Wetter wurde warm."}),
    ("pair_ta_taemph", "artikulation", ["ت", "ط"],
     "Helles Ta (ت) vs. emphatisches Ta (ط)", "التاء المرقّقة (ت) مقابل الطاء المفخّمة (ط)",
     "ت ist hell und leicht (tīn = Feigen), ط ist tief und kräftig (ṭīn = Lehm).", "التاء رقيقة مهموسة (تِين)، والطاء مفخّمة قوية مجهورة (طِين).",
     {"ar": "تِين", "latin": "tīn", "de": "Feigen", "hint_ar": "فَاكِهَةٌ حُلْوَةٌ", "vowel": "lang", "statement_ar": "أَكَلْنَا تِينًا طَازَجًا.", "statement_de": "Wir aßen frische Feigen."},
     {"ar": "طِين", "latin": "ṭīn", "de": "Lehm / Ton", "hint_ar": "تُرَابٌ مَمْزُوجٌ بِالمَاءِ", "vowel": "lang", "statement_ar": "صَنَعَ الفَخَّارُ إِنَاءً مِنَ الطِّينِ.", "statement_de": "Der Töpfer formte ein Gefäß aus Ton."}),
    ("pair_kaf_qaf", "artikulation", ["ك", "ق"],
     "Vorderes Kaf (ك) vs. tiefes Qaf (ق)", "الكاف الأمامية (ك) مقابل القاف العميقة (ق)",
     "Berühmtes Minimalpaar: كَلْب (Hund, vorderes k) vs. قَلْب (Herz, tiefes q).", "مثال شهير لإتقان القاف: «كَلْب» من وسط الحنك، و«قَلْب» من أقصى اللسان.",
     {"ar": "كَلْب", "latin": "kalb", "de": "Hund", "hint_ar": "حَيَوَانٌ وَفِيٌّ", "vowel": "kurz", "statement_ar": "الكَلْبُ وَفِيٌّ لِصَاحِبِهِ.", "statement_de": "Der Hund ist seinem Besitzer treu."},
     {"ar": "قَلْب", "latin": "qalb", "de": "Herz", "hint_ar": "مَوْضِعُ المَحَبَّةِ", "vowel": "kurz", "statement_ar": "القَلْبُ الطَّيِّبُ يَنْشُرُ السَّلَامَ.", "statement_de": "Ein gutes Herz verbreitet Frieden."}),
    ("pair_ha_haemph", "artikulation", ["ه", "ح"],
     "Weiches Ha (ه) vs. tiefes Rachen-Ha (ح)", "الهاء الخفيفة (ه) مقابل الحاء الحلقية (ح)",
     "ه ist ein lockeres 'h', ح ein kräftiges, warmes Hauchen aus dem mittleren Rachen.", "الهاء تخرج بسهولة من أقصى الحلق، والحاء تحتاج تضييقاً لطيفاً في وسط الحلق.",
     {"ar": "هَرَم", "latin": "haram", "de": "Pyramide", "hint_ar": "بِنَاءٌ تَارِيخِيٌّ", "vowel": "kurz", "statement_ar": "شَاهَدْنَا الهَرَمَ الكَبِيرَ.", "statement_de": "Wir sahen die große Pyramide."},
     {"ar": "حَرَم", "latin": "ḥaram", "de": "Campus / Heiligtum", "hint_ar": "الحَرَمُ الجَامِعِيُّ", "vowel": "kurz", "statement_ar": "الحَرَمُ الجَامِعِيُّ وَاسِعٌ.", "statement_de": "Der Universitätscampus ist weitläufig."}),
    ("pair_ha_kha", "artikulation", ["ح", "خ"],
     "Klares Rachen-Ha (ح) vs. reibendes Cha (خ)", "الحاء الصافية (ح) مقابل الخاء الاحتكاكية (خ)",
     "ح kratzt niemals; خ hat die deutliche Reibung wie im deutschen 'Bach'.", "الحاء صافية بلا خشخشة، والخاء تخرج من أدنى الحلق باحتكاك واضح.",
     {"ar": "حَال", "latin": "ḥāl", "de": "Zustand / Befinden", "hint_ar": "الوَضْعُ وَالصِّحَّةُ", "vowel": "lang", "statement_ar": "كَيْفَ الحَالُ اليَوْمَ؟", "statement_de": "Wie geht es dir heute?"},
     {"ar": "خَال", "latin": "khāl", "de": "Onkel (mütterl.)", "hint_ar": "أَخُو الأُمِّ", "vowel": "lang", "statement_ar": "زَارَنَا خَالِي فِي العُطْلَةِ.", "statement_de": "Mein Onkel besuchte uns in den Ferien."}),
    ("pair_dal_dad", "artikulation", ["د", "ض"],
     "Helles Dal (د) vs. emphatisches Dad (ض)", "الدال المرقّقة (د) مقابل الضاد المفخّمة (ض)",
     "Höre das helle دَرْب gegenüber dem tiefen, vollen ضَرْب.", "اسمع النعومة في «دَرْب» مقابل القوّة والامتلاء في «ضَرْب».",
     {"ar": "دَرْب", "latin": "darb", "de": "Pfad / Weg", "hint_ar": "طَرِيقٌ وَمَمَرٌّ", "vowel": "kurz", "statement_ar": "الدَّرْبُ مَلِيءٌ بِالأَشْجَارِ.", "statement_de": "Der Pfad ist voller Bäume."},
     {"ar": "ضَرْب", "latin": "ḍarb", "de": "Multiplikation / Schlag", "hint_ar": "عَمَلِيَّةٌ حِسَابِيَّةٌ", "vowel": "kurz", "statement_ar": "تَعَلَّمْنَا جَدْوَلَ الضَّرْبِ.", "statement_de": "Wir lernten das Einmaleins."}),
]


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    pos_de = {"initial": "Am Anfang", "medial": "In der Mitte", "final": "Am Ende"}
    pos_ar = {"initial": "فِي البِدَايَة", "medial": "فِي الوَسَط", "final": "فِي النِّهَايَة"}

    letters_out = []
    for order, row in enumerate(LETTERS_SPEC, start=1):
        (lid, letter, name_de, name_ar, latin, ipa, group_de, group_ar, zone, is_sun, connects_left,
         pt_de, pt_ar, how_de, how_ar, tip_de, tip_ar, v_de, v_ar, a_de, a_ar, words_raw) = row

        words_out = []
        for w_id, pos, vtype, ar, ar_plain, syll, w_lat, w_de, hint_ar, s_ar, s_lat, s_de in words_raw:
            rkey = RASTER_ALIASES.get(w_id, w_id)
            img_url = RASTER_IMAGES.get(rkey, f"/static/media/images/{w_id}.svg")
            words_out.append({
                "id": w_id,
                "letter_id": lid,
                "target_letter": letter,
                "position": pos,
                "position_label_de": pos_de[pos],
                "position_label_ar": pos_ar[pos],
                "vowel_type": vtype,
                "ar": ar,
                "ar_plain": ar_plain,
                "syllables": syll,
                "latin": w_lat,
                "de": w_de,
                "hint_ar": hint_ar,
                "statement_ar": s_ar,
                "statement_latin": s_lat,
                "statement_de": s_de,
                "image_url": img_url,
                "image_kind": "watercolor" if rkey in RASTER_IMAGES else "editorial_svg",
                "audio_url": "",
                "statement_audio_url": "",
            })

        letters_out.append({
            "id": lid,
            "order": order,
            "letter": letter,
            "name_de": name_de,
            "name_ar": name_ar,
            "latin": latin,
            "ipa": ipa,
            "group_de": group_de,
            "group_ar": group_ar,
            "zone": zone,
            "sun_moon_de": "Sonnenbuchstabe" if is_sun else "Mondbuchstabe",
            "sun_moon_ar": "حَرْف شَمْسِيّ" if is_sun else "حَرْف قَمَرِيّ",
            "connects_left": connects_left,
            "articulation": {
                "point_de": pt_de,
                "point_ar": pt_ar,
                "how_to_de": how_de,
                "how_to_ar": how_ar,
                "tip_de": tip_de,
                "tip_ar": tip_ar,
                "voicing_de": v_de,
                "voicing_ar": v_ar,
                "airflow_de": a_de,
                "airflow_ar": a_ar,
            },
            "forms": make_forms(letter, connects_left),
            "vowels": make_vowels(letter, latin),
            "words": words_out,
        })

    pairs_out = []
    for pid, cat, lets, f_de, f_ar, t_de, t_ar, side_a, side_b in WORD_PAIRS:
        pairs_out.append({
            "id": pid,
            "category": cat,
            "category_label_de": "Kurzvokal ↔ Langvokal" if cat == "vokal" else "Artikulations-Minimalpaar",
            "category_label_ar": "حَرَكَة قَصِيرَة ↔ مَدّ طَوِيل" if cat == "vokal" else "ثُنَائِيَّات المَخَارِج",
            "letters": lets,
            "focus_de": f_de,
            "focus_ar": f_ar,
            "tip_de": t_de,
            "tip_ar": t_ar,
            "a": side_a,
            "b": side_b,
        })

    template = {
        "id": "arabic-level-1-bilingual-v2",
        "title_de": "Bayan · Arabisch lernen (Stufe 1)",
        "title_ar": "بَيَان · تَعَلُّمُ اللُّغَةِ العَرَبِيَّةِ (المُسْتَوَى الأَوَّل)",
        "language": "Arabisch (Hocharabisch / الفصحى)",
        "language_code": "ar-SA",
        "version": "2.0.0",
        "zones": ZONES,
        "letters": letters_out,
        "word_pairs": pairs_out,
    }

    out_file = DATA_DIR / "arabic_level1_template.json"
    out_file.write_text(json.dumps(template, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated bilingual {out_file}: {len(letters_out)} letters, {sum(len(l['words']) for l in letters_out)} words, {len(pairs_out)} pairs.")


if __name__ == "__main__":
    main()
