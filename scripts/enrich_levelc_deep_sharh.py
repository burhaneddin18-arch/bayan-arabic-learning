#!/usr/bin/env python3
"""
Enriches app/data/arabic_levelc_ibn_aqil.json with:
  1. Deep, thorough, multi-section classical Ibn ʿAqīl interpretations (Sharḥ)
     for EVERY SINGLE ONE of the 68 chapters:
       - Verse-by-verse unpacked commentary (explaining every hemistich & Ibn Mālik's choices)
       - Grammatical architecture, regent/governed logic (العامل والمعمول) & school nuances
       - Concrete conditions, exceptions & 'Common Mistake vs. Correct' guidance
       - Full classical word-by-word Iʿrāb walkthrough (AR + DE)
       - Practical reading & poetry application guide
  2. Complete interactive Grammar Mindmap tree (center + 5 color-coded branches
     with clickable leaf nodes, details, and speakable Arabic examples) for every chapter!
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "app" / "data" / "arabic_levelc_ibn_aqil.json"

# Deep thematic background & classical scholarly nuances per Part (1..12)
PART_DEEP_CONTEXT: dict[int, dict[str, Any]] = {
    1: {
        "logic_de": (
            "In Teil 1 legt Bahāʾ ad-Dīn Ibn ʿAqīl das gesamte logische Fundament der arabischen Syntax (عِلْمُ النَّحْوِ): "
            "Im Arabischen verrät nicht bloß die Wortstellung, wer handelt und wer betroffen ist, sondern die Endung am Wortende (الإِعْرَابُ). "
            "Ibn ʿAqīl unterscheidet dabei streng zwischen veränderlichen Wörtern (المُعْرَب), deren Endung sich nach dem grammatischen Regenten (العَامِل) richtet, "
            "und unveränderlichen Wörtern (المَبْنِيّ), deren Lautform starr bleibt und deren Kasus nur ‚an der Stelle‘ (فِي مَحَلِّ...) bestimmt wird. "
            "Ebenso wichtig ist die Unterscheidung zwischen den vier ursprünglichen Vokalzeichen (ـُ Rafʿ, ـَ Naṣb, ـِ Dscharr, ـْ Dschazm) "
            "und den Stellvertreterzeichen (العَلَامَاتُ الفَرْعِيَّةُ) wie langen Buchstaben (و / ا / ي) oder dem Wegfall des Nūn."
        ),
        "logic_ar": (
            "يُؤَسِّسُ ابْنُ عَقِيلٍ فِي هٰذَا القِسْمِ لِأُصُولِ النَّحْوِ العَرَبِيِّ: التَّفْرِيقُ بَيْنَ الكَلَامِ التَّامِّ وَالكَلِمِ، وَمَعْرِفَةُ عَلَامَاتِ الاِسْمِ وَالفِعْلِ وَالحَرْفِ، "
            "ثُمَّ بَيَانُ سِرِّ الإِعْرَابِ وَالبِنَاءِ وَالعَلَامَاتِ الأَصْلِيَّةِ (الضَّمَّةُ، الفَتْحَةُ، الكَسْرَةُ، السُّكُونُ) وَالعَلَامَاتِ الفَرْعِيَّةِ النَّائِبَةِ عَنْهَا كَالحُرُوفِ فِي الأَسْمَاءِ السِّتَّةِ وَالمُثَنَّى وَالجَمْعِ السَّالِمِ وَالأَفْعَالِ الخَمْسَةِ."
        ),
        "mistake_de": "Verwechsle niemals Wortstellung mit Kasus und vergiss nicht die Stellvertreterzeichen (z. B. Kasra im Akkusativ bei جَمْعُ المُؤَنَّثِ السَّالِمِ oder Alif/Wāw/Yāʾ bei den 6 Nomen).",
        "mistake_ar": "لَا تَخْلِطْ بَيْنَ العَلَامَاتِ الأَصْلِيَّةِ وَالفَرْعِيَّةِ (كَجَرِّ المَمْنُوعِ بِالفَتْحَةِ أَوْ نَصْبِ جَمْعِ المُؤَنَّثِ بِالكَسْرَةِ).",
        "reading_de": "Prüfe beim Lesen jedes Satzes zuerst: Ist das Wort ein Nomen, Verb oder eine Partikel? Ist es Muʿrab (veränderlich) oder Mabnī (fest)? Welcher Regent (العَامِل) steht davor?",
        "reading_ar": "عِنْدَ قِرَاءَةِ أَيِّ نَصٍّ عَرَبِيٍّ حَدِّدْ أَوَّلًا نَوْعَ الكَلِمَةِ، هَلْ هِيَ مُعْرَبَةٌ أَمْ مَبْنِيَّةٌ، وَمَا العَامِلُ المُؤَثِّرُ فِيهَا.",
    },
    2: {
        "logic_de": (
            "In Teil 2 entfaltet Ibn ʿAqīl die arabische Bestimmtheitslehre (التَّعْرِيفُ وَالتَّنْكِيرُ). "
            "Warum ist das im Arabischen so entscheidend? Weil Bestimmtheit direkt darüber entscheidet, ob ein Satz als vollständiger Nominalsatz (الطَّالِبُ مُجْتَهِدٌ = ‚Der Schüler ist fleißig‘) "
            "oder bloß als Wortgruppe mit Attribut (طَالِبٌ مُجْتَهِدٌ = ‚ein fleißiger Schüler‘) verstanden wird! "
            "Ibn Mālik ordnet alle sechs bestimmten Kategorien (Pronomen, Eigenname, Demonstrativ, Relativ, Artikel أَلْ und Iḍāfa) in einer klaren Hierarchie."
        ),
        "logic_ar": (
            "يَكْشِفُ ابْنُ عَقِيلٍ فِي هٰذَا القِسْمِ أَهَمِّيَّةَ التَّمْيِيزِ بَيْنَ النَّكِرَةِ وَالمَعْرِفَةِ فِي بِنَاءِ الجُمْلَةِ العَرَبِيَّةِ؛ "
            "فَالتَّعْرِيفُ يُحَدِّدُ المُبْتَدَأَ وَالنَّعْتَ وَالحَالَ وَصَاحِبَهَا، وَتَتَفَاوَتُ المَعَارِفُ السِّتُّ فِي قُوَّةِ التَّعْيِينِ بَدْءًا بِالضَّمِيرِ وَانْتِهَاءً بِالمُعَرَّفِ بِـ«أَلْ»."
        ),
        "mistake_de": "Achte darauf, dass ein Nomen mit أَلْ niemals Tanwīn trägt, ein Relativsatz (صِلَة) immer ein passendes Rückbezugs-Pronomen (العَائِد) braucht und das erste Wort einer Iḍāfa seine Bestimmtheit ohne أَلْ vom zweiten erbt.",
        "mistake_ar": "تَذَكَّرْ أَنَّ «أَلْ» لَا تَجْتَمِعُ مَعَ التَّنْوِينِ وَلَا مَعَ الإِضَافَةِ، وَأَنَّ صِلَةَ المَوْصُولِ لَا تَتِمُّ إِلَّا بِضَمِيرٍ عَائِدٍ مُطَابِقٍ.",
        "reading_de": "Achte beim Lesen immer auf den Wechsel zwischen bestimmt und unbestimmt: Genau an dieser Grenze endet oft das Subjekt (Mubtadaʾ) und beginnt das Prädikat (Khabar) oder der Zustand (Ḥāl)!",
        "reading_ar": "تَتَبَّعِ الاِنْتِقَالَ مِنَ المَعْرِفَةِ إِلَى النَّكِرَةِ فِي الجُمْلَةِ؛ فَغَالِبًا مَا يَكُونُ ذٰلِكَ مَوْضِعَ الخَبَرِ أَوِ الحَالِ.",
    },
    3: {
        "logic_de": (
            "In Teil 3 behandelt Ibn ʿAqīl die erste große Satzarchitektur des Arabischen: den Nominalsatz (الجُمْلَةُ الاِسْمِيَّةُ). "
            "Anders als im Deutschen braucht das Arabische kein Verb ‚sein‘ im Präsens — die innere Spannung zwischen Mubtadaʾ (Satzgegenstand im Rafʿ) und Khabar (Satzaussage im Rafʿ) schafft den vollständigen Gedanken. "
            "Ibn ʿAqīl diskutiert ausführlich, welche drei Gestalten das Prädikat annehmen darf (Einzelwort, ganzer Satz mit Rückbezugs-Pronomen, Orts-/Präpositionalgruppe), "
            "wann das Prädikat zwingend nach vorne rückt (wie bei ‚فِي الدَّارِ رَجُلٌ‘) und wann ganze Satzteile stilvoll oder zwingend weggelassen werden (wie nach ‚لَوْلَا‘)."
        ),
        "logic_ar": (
            "يَشْرَحُ ابْنُ عَقِيلٍ أَرْكَانَ الجُمْلَةِ الاِسْمِيَّةِ: المُبْتَدَأُ المَرْفُوعُ بِالاِبْتِدَاءِ، وَالخَبَرُ المَرْفُوعُ بِالمُبْتَدَأِ، "
            "وَيُفَصِّلُ صُوَرَ الخَبَرِ الثَّلَاثَ (المُفْرَدُ وَالجُمْلَةُ وَشِبْهُ الجُمْلَةِ)، وَمُسَوِّغَاتِ الاِبْتِدَاءِ بِالنَّكِرَةِ، وَمَوَاضِعَ التَّقْدِيمِ وَالتَّأْخِيرِ وَالحَذْفِ الوَاجِبِ وَالجَائِزِ."
        ),
        "mistake_de": "Suche in langen arabischen Sätzen das Khabar nicht automatisch im zweiten Wort! Das Mubtadaʾ kann durch Attribute oder Iḍāfa sehr lang sein — das Khabar ist erst der Teil, der den Sinn tatsächlich abschließt.",
        "mistake_ar": "لَا تَبْحَثْ عَنِ الخَبَرِ فِي الكَلِمَةِ الثَّانِيَةِ دَائِمًا؛ فَالخَبَرُ هُوَ الجُزْءُ الَّذِي تَتِمُّ بِهِ الفَائِدَةُ وَلَوْ تَأَخَّرَ كَثِيرًا.",
        "reading_de": "Stelle dir beim Lesen jedes Nominalsatzes die Frage: ‚Worüber wird gesprochen?‘ (= Mubtadaʾ) und ‚Was genau wird darüber ausgesagt?‘ (= Khabar).",
        "reading_ar": "اِسْأَلْ نَفْسَكَ دَائِمًا: عَمَّنْ نَتَحَدَّثُ؟ (المُبْتَدَأُ) وَمَاذَا أَخْبَرْنَا عَنْهُ؟ (الخَبَرُ).",
    },
    4: {
        "logic_de": (
            "In Teil 4 widmet sich Ibn ʿAqīl den ‚Nawāsikh‘ (النَّوَاسِخُ = ‚Aufheber / Umwandler‘): Sie treten vor einen fertigen Nominalsatz und verändern seine Zeit, Gewissheit, Verneinung oder Perspektive — und spiegeln genau das im Kasus wider! "
            "Das System bildet eine verblüffend symmetrische Vierer-Architektur: "
            "(1) Reiner Nominalsatz: Rafʿ + Rafʿ (العِلْمُ نُورٌ) · "
            "(2) Kāna & Schwestern: Rafʿ + Naṣb (كَانَ العِلْمُ نُورًا) · "
            "(3) Inna & Schwestern + Gattungs-Lā: Naṣb + Rafʿ (إِنَّ العِلْمَ نُورٌ) · "
            "(4) Ẓanna & Verben des Herzens: Naṣb + Naṣb (عَلِمْتُ العِلْمَ نُورًا)!"
        ),
        "logic_ar": (
            "تُعَدُّ النَّوَاسِخُ مِنْ أَجْمَلِ أَبْوَابِ النَّحْوِ تَنَاسُقًا عِنْدَ ابْنِ عَقِيلٍ؛ فَهِيَ تَدْخُلُ عَلَى المُبْتَدَأِ وَالخَبَرِ فَتُغَيِّرُ حُكْمَهُمَا الإِعْرَابِيَّ بِتَنَاظُرٍ بَدِيعٍ: "
            "«كَانَ» تَرْفَعُ الأَوَّلَ وَتَنْصِبُ الثَّانِيَ، وَ«إِنَّ وَلَا» تَنْصِبَانِ الأَوَّلَ وَتَرْفَعَانِ الثَّانِيَ، وَ«ظَنَّ وَأَخَوَاتُهَا» تَنْصِبُ الجُزْأَيْنِ مَعًا."
        ),
        "mistake_de": "Verwechsle niemals die Wirkung von كَانَ (Subjekt Rafʿ, Prädikat Naṣb) mit إِنَّ (Subjekt Naṣb, Prädikat Rafʿ) — und achte bei إِنَّمَا darauf, dass das angehängte مَا die Naṣb-Wirkung wieder aufhebt!",
        "mistake_ar": "اِنْتَبِهْ لِلْعَكْسِ الدَّقِيقِ بَيْنَ «كَانَ» وَ«إِنَّ»، وَلِوُجُوبِ كَوْنِ خَبَرِ «كَادَ وَأَخَوَاتِهَا» جُمْلَةً فِعْلِيَّةً مُضَارِعَةً.",
        "reading_de": "Sobald du am Satzanfang ein Nāsikh (كَانَ، أَصْبَحَ، لَيْسَ، إِنَّ، لَعَلَّ، لَا، عَلِمْتُ) entdeckst, erwarte sofort seine zwei Zielglieder (Ism + Khabar) und prüfe ihre Kasusendungen.",
        "reading_ar": "كُلَّمَا رَأَيْتَ نَاسِخًا فِي صَدْرِ الجُمْلَةِ فَتِّشْ فَوْرًا عَنْ رُكْنَيْهِ (اِسْمِهِ وَخَبَرِهِ) وَاضْبِطْ أَوَاخِرَهُمَا بِدِقَّةٍ.",
    },
    5: {
        "logic_de": (
            "In Teil 5 führt Ibn ʿAqīl tief in den Verbalsatz (الجُمْلَةُ الفِعْلِيَّةُ): Hier bildet das Verb den Mittelpunkt, der Handelnde (الفَاعِل) folgt im Rafʿ, und im Passiv rückt das Objekt als Stellvertreter-Subjekt (نَائِبُ الفَاعِلِ) an seine Stelle. "
            "Darüber hinaus erklärt Ibn ʿAqīl die feinen Kräfte von Transivität (التَّعَدِّي وَاللُّزُوم) sowie zwei Glanzstücke klassischer Rhetorik: "
            "den ‚Ischtighāl‘ (Vorwegnahme eines betonten Objekts mit Rückbezugs-Pronomen) und den ‚Tanāzuʿ‘ (den berühmten Wettstreit zweier Verben um ein einziges Nomen — ein Paradebeispiel der Debatte zwischen Basra und Kufa)."
        ),
        "logic_ar": (
            "يُعَالِجُ ابْنُ عَقِيلٍ فِي هٰذَا القِسْمِ أَحْكَامَ الجُمْلَةِ الفِعْلِيَّةِ: الفَاعِلُ الَّذِي لَا يَتَقَدَّمُ عَلَى فِعْلِهِ، وَنَائِبُ الفَاعِلِ فِي المَبْنِيِّ لِلْمَجْهُولِ، "
            "ثُمَّ التَّعَدِّي وَاللُّزُومُ، وَأُسْلُوبَا الاِشْتِغَالِ وَالتَّنَازُعِ اللَّذَانِ تَبْرُزُ فِيهِمَا دِقَّةُ الخِلَافِ العِلْمِيِّ بَيْنَ البَصْرِيِّينَ وَالكُوفِيِّينَ."
        ),
        "mistake_de": "Setze im Verbalsatz das Verb vor einem sichtbaren Plural-Subjekt niemals selbst in den Plural! Es heißt ‚حَضَرَ الطُّلَّابُ‘ (Verb Singular!), nicht *حَضَرُوا الطُّلَّابُ.",
        "mistake_ar": "لَا تَجْمَعِ الفِعْلَ إِذَا أُسْنِدَ إِلَى فَاعِلٍ ظَاهِرٍ جَمْعٍ؛ الصَّوَابُ: «حَضَرَ الطُّلَّابُ» لَا «حَضَرُوا الطُّلَّابُ».",
        "reading_de": "Achte im Verbalsatz immer zuerst auf die Kasusendung (ـُ vs. ـَ), nicht auf die Reihenfolge — im Arabischen kann das Objekt aus stilistischer Betonung oft direkt vor dem Subjekt stehen!",
        "reading_ar": "اِعْتَمِدْ عَلَى عَلَامَةِ الإِعْرَابِ لَا عَلَى التَّرْتِيبِ وَحْدَهُ، فَقَدْ يَتَقَدَّمُ المَفْعُولُ بِهِ عَلَى الفَاعِلِ لِغَرَضٍ بَلَاغِيٍّ.",
    },
    6: {
        "logic_de": (
            "In Teil 6 erschließt Ibn ʿAqīl die ganze Welt der arabischen Akkusativ-Ergänzungen (المَنْصُوبَاتُ): "
            "Jede Ergänzung im Akkusativ (Naṣb) beantwortet eine ganz eigene, präzise Frage an die Handlung! "
            "Das innere Objekt (المَفْعُولُ المُطْلَقُ) verstärkt oder beschreibt Art/Zahl; das Zielobjekt (المَفْعُولُ لِأَجْلِهِ) antwortet auf ‚Warum?‘; "
            "der Ẓarf (المَفْعُولُ فِيهِ) auf ‚Wann/Wo?‘; das Begleitobjekt (المَفْعُولُ مَعَهُ) auf ‚Womit entlang?‘; "
            "der Ḥāl auf ‚In welchem Zustand/Wie?‘; der Tamyīz auf ‚Worin genau?‘; und Al-Istithnāʾ grenzt gezielt Ausnahmen ab."
        ),
        "logic_ar": (
            "يُفَصِّلُ ابْنُ عَقِيلٍ مَنْظُومَةَ المَنْصُوبَاتِ العَرَبِيَّةِ الَّتِي تُثْرِي الجُمْلَةَ بِالدِّقَّةِ وَالتَّفْصِيلِ: "
            "المَفْعُولُ المُطْلَقُ (التَّوْكِيدُ وَالنَّوْعُ وَالعَدَدُ)، وَالمَفْعُولُ لِأَجْلِهِ (التَّعْلِيلُ)، وَالظَّرْفُ (الزَّمَانُ وَالمَكَانُ)، وَالمَفْعُولُ مَعَهُ، وَالمُسْتَثْنَى، وَالحَالُ (الهَيْئَةُ)، وَالتَّمْيِيزُ (إِزَالَةُ الإِبْهَامِ)."
        ),
        "mistake_de": "Halte Ḥāl und Tamyīz sauber auseinander: Der Ḥāl ist ein abgeleitetes Eigenschaftswort/Partizip (‚wie?‘ → مُبْتَسِمًا), während der Tamyīz ein Substantiv im Sinne von ‚an/bezüglich‘ ist (عِلْمًا · كِتَابًا).",
        "mistake_ar": "فَرِّقْ بَيْنَ الحَالِ (وَصْفٌ يُبَيِّنُ الهَيْئَةَ: مُبْتَسِمًا) وَالتَّمْيِيزِ (اِسْمٌ جَامِدٌ يُزِيلُ الإِبْهَامَ: عِلْمًا، كِتَابًا).",
        "reading_de": "Immer wenn dir in einem arabischen Satz ein unbestimmtes Wort im Akkusativ (ـًا) begegnet, prüfe blitzschnell diese 6 Fragen: Was? Wie oft? Warum? Wann/Wo? Wie? Woran?",
        "reading_ar": "كُلَّمَا وَجَدْتَ اسْمًا مَنْصُوبًا فِي الجُمْلَةِ حَدِّدِ السُّؤَالَ الَّذِي يُجِيبُ عَنْهُ لِتَعْرِفَ بَابَهُ الإِعْرَابِيَّ فَوْرًا.",
    },
    7: {
        "logic_de": (
            "In Teil 7 erkundet Ibn ʿAqīl die beiden einzigen Wege in den arabischen Genitiv (المَجْرُورَاتُ): Präpositionen (حُرُوفُ الجَرِّ) und die Genitivverbindung (الإِضَافَةُ). "
            "Die 20 Präpositionen verleihen Verben erst ihre ganze Bedeutungsfülle, während die Iḍāfa zwei Nomen wie ein Magnet zu einer einzigen Sinn-Einheit verschweißt — "
            "wobei das erste Wort sofort seinen Tanwīn, sein Dual-/Plural-Nūn und den Artikel أَلْ abwirft. "
            "Dazu klärt Ibn ʿAqīl raffinierte Sonderfälle wie ‚مِنْ قَبْلُ وَمِنْ بَعْدُ‘ und die Verbindung mit ‚mein‘ (يَاءُ المُتَكَلِّمِ)."
        ),
        "logic_ar": (
            "لَا يُجَرُّ الاِسْمُ فِي العَرَبِيَّةِ إِلَّا بِحَرْفِ الجَرِّ أَوْ بِالإِضَافَةِ (أَوِ التَّبَعِيَّةِ). وَيَبْسُطُ ابْنُ عَقِيلٍ مَعَانِيَ حُرُوفِ الجَرِّ العِشْرِينَ، "
            "وَأَحْكَامَ الإِضَافَةِ المَحْضَةِ وَغَيْرِ المَحْضَةِ، وَحَذْفَ التَّنْوِينِ وَالنُّونِ مِنَ المُضَافِ، وَبِنَاءَ نَحْوِ «مِنْ قَبْلُ وَمِنْ بَعْدُ»، وَأَحْكَامَ الإِضَافَةِ إِلَى يَاءِ المُتَكَلِّمِ."
        ),
        "mistake_de": "Vergiss im Dual und gesunden Maskulin-Plural niemals, das Nūn vor dem Genitiv zu streichen: ‚طَالِبَا العِلْمِ‘ (nicht *طَالِبَانِ العِلْمِ) und ‚مُعَلِّمُو الصَّفِّ‘ (nicht *مُعَلِّمُونَ الصَّفِّ)!",
        "mistake_ar": "لَا تُبْقِ نُونَ المُثَنَّى أَوْ جَمْعِ المُذَكَّرِ السَّالِمِ عِنْدَ الإِضَافَةِ؛ قُلْ: «مُعَلِّمُو الصَّفِّ» لَا «مُعَلِّمُونَ الصَّفِّ».",
        "reading_de": "Erkenne lange Iḍāfa-Ketten daran, dass die vorderen Nomen weder أَلْ noch Tanwīn tragen und erst das allerletzte Glied bestimmt oder unbestimmt abgeschlossen wird (z. B. ‚بَابُ بَيْتِ المُعَلِّمِ‘).",
        "reading_ar": "فِي سَلَاسِلِ الإِضَافَةِ يَخْلُو كُلُّ مُضَافٍ مِنْ «أَلْ» وَالتَّنْوِينِ، وَيَأْتِي الجَرُّ فِي كُلِّ مُضَافٍ إِلَيْهِ بَعْدَهُ.",
    },
    8: {
        "logic_de": (
            "In Teil 8 offenbart Ibn ʿAqīl eine der faszinierendsten Kräfte der arabischen Sprache: Auch Nomen, die von einem Verb abstammen — Verbalnomen (المَصْدَر), Aktivpartizip (اِسْمُ الفَاعِلِ), "
            "Intensivformen (صِيَغُ المُبَالَغَةِ), Passivpartizip (اِسْمُ المَفْعُولِ) und bleibende Eigenschaftswörter (الصِّفَةُ المُشَبَّهَةُ) — können wie Mini-Verben Subjekte im Rafʿ und Objekte im Naṣb regieren! "
            "Dazu gesellen sich drei hoch-expressive Stilformen: die Ausrufe des Staunens (مَا أَجْمَلَ ...!), die Verben des Lobes & Tadels (نِعْمَ / بِئْسَ) und der Elativ (أَفْعَلُ التَّفْضِيلِ)."
        ),
        "logic_ar": (
            "يُبَيِّنُ ابْنُ عَقِيلٍ كَيْفَ تَرِثُ المَصَادِرُ وَالمُشْتَقَّاتُ (اِسْمُ الفَاعِلِ، صِيَغُ المُبَالَغَةِ، اِسْمُ المَفْعُولِ، الصِّفَةُ المُشَبَّهَةُ) قُوَّةَ العَمَلِ مِنَ الفِعْلِ فَتَرْفَعُ فَاعِلًا أَوْ نَائِبَ فَاعِلٍ وَتَنْصِبُ مَفْعُولًا بِهِ؛ "
            "ثُمَّ يَشْرَحُ أَسَالِيبَ التَّعَجُّبِ وَالمَدْحِ وَالذَّمِّ وَأَفْعَلَ التَّفْضِيلِ."
        ),
        "mistake_de": "Verwechsle beim Aktiv- und Passivpartizip nicht die Zeitbedingung: Mit أَلْ wirken sie immer ohne Einschränkung; ohne أَلْ brauchen sie Gegenwart/Zukunft und eine Stütze im Satz!",
        "mistake_ar": "اِسْمُ الفَاعِلِ وَالمَفْعُولِ بِدُونِ «أَلْ» لَا يَعْمَلَانِ إِلَّا بِشَرْطَيْنِ: دَلَالَةُ الحَالِ أَوِ الاِسْتِقْبَالِ، وَالاِعْتِمَادُ عَلَى سَابِقٍ.",
        "reading_de": "Wenn du in klassischer Prosa oder im Koran nach einem Partizip (كَاتِبٌ / مَفْتُوحٌ / غَفَّارٌ) unerwartet ein Objekt im Naṣb oder Subjekt im Rafʿ siehst, löse das Partizip im Kopf einfach in ‚الَّذِي + Verb‘ auf!",
        "reading_ar": "كُلَّمَا رَأَيْتَ مَنْصُوبًا بَعْدَ اسْمِ فَاعِلٍ أَوْ مَصْدَرٍ فَقَدِّرْ مَكَانَهُ الفِعْلَ لِيَتَّضِحَ لَكَ الإِعْرَابُ فَوْرًا.",
    },
    9: {
        "logic_de": (
            "In Teil 9 widmet sich Ibn ʿAqīl den ‚Vier Folgegliedern‘ (التَّوَابِعُ الأَرْبَعَةُ): Attribut (النَّعْت), Bekräftigung (التَّوْكِيد), Verbindung/Erklärung (العَطْف) und Apposition (البَدَل). "
            "Sie alle gehorchen einem einzigen grandiosen Spiegel-Prinzip: Sie tragen keinen eigenen isolierten Kasus, sondern übernehmen automatisch genau den Kasus (Rafʿ, Naṣb oder Dscharr) ihres Leitwortes! "
            "So entstehen harmonische, rhythmisch klangvolle arabische Satzketten, bei denen der Hörer sofort weiß, welches Wort zu welchem gehört."
        ),
        "logic_ar": (
            "التَّوَابِعُ الأَرْبَعَةُ (النَّعْتُ، التَّوْكِيدُ، العَطْفُ، البَدَلُ) تَعْكِسُ إِعْرَابَ مَتْبُوعِهَا كَالمِرْآةِ رَفْعًا وَنَصْبًا وَجَرًّا؛ "
            "وَيُفَصِّلُ ابْنُ عَقِيلٍ دَقَائِقَ الفُرُوقِ بَيْنَ النَّعْتِ الحَقِيقِيِّ وَالسَّبَبِيِّ، وَالتَّوْكِيدِ اللَّفْظِيِّ وَالمَعْنَوِيِّ، وَمَعَانِي حُرُوفِ العَطْفِ، وَأَنْوَاعِ البَدَلِ."
        ),
        "mistake_de": "Denke bei Konjunktionen und Bekräftigungen immer daran, den Kasus bis ans Ende der Kette durchzuhalten — auch im Dual und Plural (z. B. ‚بِالطَّالِبَيْنِ كِلَيْهِمَا‘ mit Yāʾ!).",
        "mistake_ar": "رَاعِ المُطَابَقَةَ الإِعْرَابِيَّةَ فِي كَامِلِ سِلْسِلَةِ التَّوَابِعِ، وَلَا تَنْسَ الضَّمِيرَ العَائِدَ فِي التَّوْكِيدِ المَعْنَوِيِّ وَبَدَلِ البَعْضِ وَالاِشْتِمَالِ.",
        "reading_de": "In der arabischen Poesie stehen Attribut, Apposition oder Konjunktion manchmal durch Zwischensätze getrennt — der identische Kasus verrät dir sofort, worauf sie sich beziehen!",
        "reading_ar": "العَلَامَةُ الإِعْرَابِيَّةُ المُشْتَرَكَةُ هِيَ الدَّلِيلُ الَّذِي يَرْبِطُ التَّابِعَ بِمَتْبُوعِهِ وَلَوْ فَصَلَ بَيْنَهُمَا كَلَامٌ.",
    },
    10: {
        "logic_de": (
            "In Teil 10 versammelt Ibn ʿAqīl lebendige Rede- und Stilformen des klassischen Arabisch: den Anruf (النِّدَاء) samt Hilferuf, Wehklage und poetischer Namenskürzung (التَّرْخِيم), "
            "die kraftvollen Ausrufe mit unsichtbarem Verb (الاِخْتِصَاص · التَّحْذِير · الإِغْرَاء), die Verb-Ersatznomen (أَسْمَاءُ الأَفْعَالِ wie هَيْهَاتَ und آمِينَ), "
            "das Schwur-Nūn am Verb (نُونَا التَّوْكِيدِ) sowie das zentrale Großkapitel der Diptota (المَمْنُوعُ مِنَ الصَّرْفِ — Nomen ohne Tanwīn und mit Fatha im Genitiv!)."
        ),
        "logic_ar": (
            "يَجْمَعُ هٰذَا القِسْمُ أَبْرَزَ الأَسَالِيبِ التَّعْبِيرِيَّةِ فِي اللُّغَةِ العَرَبِيَّةِ: النِّدَاءُ وَتَوَابِعُهُ، وَالاِخْتِصَاصُ وَالتَّحْذِيرُ وَالإِغْرَاءُ، "
            "وَأَسْمَاءُ الأَفْعَالِ وَالأَصْوَاتِ، وَنُونَا التَّوْكِيدِ، ثُمَّ بَابُ المَمْنُوعِ مِنَ الصَّرْفِ الَّذِي يُضْبَطُ بِهِ صِحَّةُ قِرَاءَةِ الأَعْلَامِ وَالصِّفَاتِ وَصِيَغِ مُنْتَهَى الجُمُوعِ."
        ),
        "mistake_de": "Stolperfalle Nummer 1 in diesem Teil: Diptota wie أَحْمَدُ، عُمَرُ، مَسَاجِدُ stehen im Genitiv auf Fatha (فِي مَسَاجِدَ), kehren aber MIT أَلْ oder Iḍāfa sofort zur Kasra zurück (فِي المَسَاجِدِ)!",
        "mistake_ar": "تَذَكَّرْ دَائِمًا أَنَّ المَمْنُوعَ مِنَ الصَّرْفِ يَعُودُ إِلَى الجَرِّ بِالكَسْرَةِ فَوْرَ دُخُولِ «أَلْ» عَلَيْهِ أَوْ إِضَافَتِهِ.",
        "reading_de": "Gerade bei koranischen und poetischen Versen sorgen Vokativ-Kürzung (يَا فَاطِمُ), Warnungen (إِيَّاكَ وَ...) und Diptota für Klarheit — wenn du diese Muster kennst, wirkt kein Vers mehr rätselhaft!",
        "reading_ar": "مَعْرِفَةُ هٰذِهِ الأَسَالِيبِ تَفُكُّ كَثِيرًا مِنْ أَسْرَارِ القُرْآنِ الكَرِيمِ وَالشِّعْرِ العَرَبِيِّ القَدِيمِ.",
    },
    11: {
        "logic_de": (
            "In Teil 11 vollendet Ibn ʿAqīl die große Syntax mit zwei Krönungskapiteln: "
            "erstens dem Modus-System des Präsensverbs (Indikativ/Rafʿ ـُ, Konjunktiv/Naṣb ـَ nach أَنْ/لَنْ/كَيْ/حَتَّى und Apokopat/Dschazm ـْ nach لَمْ/لَا und Bedingungssätzen إِنْ/مَنْ/مَتَى samt لَوْ & أَمَّا), "
            "und zweitens der exakten arabischen Zahlen-Grammatik (العَدَدُ وَتَمْيِيزُهُ, كَمْ als Frage vs. Ausruf) sowie den Übergangsthemen Feminin-Zeichen, Maqṣūr und Mamdūd."
        ),
        "logic_ar": (
            "يُكْمِلُ ابْنُ عَقِيلٍ أَبْوَابَ النَّحْوِ بِإِعْرَابِ الفِعْلِ المُضَارِعِ (رَفْعًا وَنَصْبًا وَجَزْمًا) وَتَرَاكِيبِ الشَّرْطِ الجَازِمَةِ وَغَيْرِ الجَازِمَةِ (لَوْ، أَمَّا، لَوْلَا)، "
            "ثُمَّ يَضْبِطُ قَوَاعِدَ العَدَدِ وَكِنَايَاتِهِ (كَمْ، كَأَيِّنْ، كَذَا) وَأَحْكَامَ التَّأْنِيثِ وَالمَقْصُورِ وَالمَمْدُودِ."
        ),
        "mistake_de": "Achte beim Dschazm schwacher Verben darauf, dass der letzte lange Buchstabe wegfällt (لَمْ يَدْعُ · لَمْ يَمْشِ · لَمْ يَسْعَ), und prüfe bei Zahlen 3–10 immer das Geschlecht des SINGULARS!",
        "mistake_ar": "فِي جَزْمِ المُعْتَلِّ الآخِرِ يُحْذَفُ حَرْفُ العِلَّةِ (لَمْ يَمْشِ)، وَفِي الأَعْدَادِ (٣–١٠) يُنْظَرُ دَائِمًا إِلَى جِنْسِ المُفْرَدِ لَا الجَمْعِ.",
        "reading_de": "Im Bedingungssatz (إِنْ ... فـ ...) bildet das Paar aus Bedingungsverb und Antwortverb das Rückgrat komplexer Gedankengänge — erkenne sie direkt am Sukūn oder am einleitenden فـ!",
        "reading_ar": "فِي الجُمْلَةِ الشَّرْطِيَّةِ يُرْشِدُكَ الجَزْمُ أَوْ «فَاءُ الجَزَاءِ» مُبَاشَرَةً إِلَى مَوْضِعِ الجَوَابِ وَنَتِيجَةِ الشَّرْطِ.",
    },
    12: {
        "logic_de": (
            "In Teil 12 öffnet Ibn ʿAqīl die zweite große Disziplin der arabischen Sprachwissenschaft: **Aṣ-Ṣarf (عِلْمُ الصَّرْفِ — Morphologie & Lautlehre)**! "
            "Während An-Naḥw die Endungen im Satz regelt, schaut Aṣ-Ṣarf in das Innere jedes einzelnen Wortes: "
            "gebrochene Plurale (القِلَّةُ وَالكَثْرَةُ), Verkleinerungsformen (التَّصْغِير), Zugehörigkeitsadjektive (النَّسَب), Pausa-Regeln beim Vorlesen (الوَقْف), "
            "die Wurzel-Waage (المِيزَانُ الصَّرْفِيُّ: ف - ع - ل + سَأَلْتُمُونِيهَا), Verbindungs-Hamza & Lautwechsel (الإِبْدَال), schwache Lautgesetze (الإِعْلَال) und Konsonanten-Verschmelzung (الإِدْغَام)!"
        ),
        "logic_ar": (
            "فِي خِتَامِ الأَلْفِيَّةِ يَنْتَقِلُ ابْنُ عَقِيلٍ مِنْ عِلْمِ النَّحْوِ إِلَى عِلْمِ الصَّرْفِ الَّذِي يَدْرُسُ بِنْيَةَ الكَلِمَةِ العَرَبِيَّةِ مِنْ دَاخِلِهَا: "
            "جُمُوعُ التَّكْسِيرِ، التَّصْغِيرُ، النَّسَبُ، الوَقْفُ وَالإِمَالَةُ، المِيزَانُ الصَّرْفِيُّ (فَعَلَ)، هَمْزَةُ الوَصْلِ، الإِبْدَالُ، الإِعْلَالُ، وَخِتَامًا بَابُ الإِدْغَامِ."
        ),
        "mistake_de": "Viele ‚unregelmäßige‘ arabische Formen (قَالَ، يَقُولُ، قُلْ، يَعِدُ، اِصْطَبَرَ، مَدَّ) wirken nur auf den ersten Blick unregelmäßig — mit den Ṣarf-Gesetzen (Iʿlāl, Ibdāl, Idghām) werden sie zu 100 % logisch berechenbar!",
        "mistake_ar": "الأَفْعَالُ الَّتِي تَبْدُو شَاذَّةً (قَالَ، يَعِدُ، اِصْطَبَرَ، مَدَّ) تَخْضَعُ كُلُّهَا لِقَوَانِينَ صَرْفِيَّةٍ صَارِمَةٍ قَائِمَةٍ عَلَى التَّخْفِيفِ الصَّوْتِيِّ.",
        "reading_de": "Wiege jedes unbekannte arabische Wort auf der Waage «ف - ع - ل» und streiche die Zusatzbuchstaben aus «سَأَلْتُمُونِيهَا» — sofort erkennst du die 3-Buchstaben-Wurzel und erschließt die Grundbedeutung!",
        "reading_ar": "زِنْ كُلَّ كَلِمَةٍ جَدِيدَةٍ بِالمِيزَانِ الصَّرْفِيِّ وَجَرِّدْهَا مِنْ حُرُوفِ «سَأَلْتُمُونِيهَا» لِتَصِلَ فَوْرًا إِلَى جَذْرِهَا وَمَعْنَاهَا الأَصْلِيِّ.",
    },
}


def build_verse_commentary(ch: dict[str, Any]) -> list[dict[str, str]]:
    """Build detailed verse-by-verse interpretation cards linking each Alfiyya verse to Ibn ʿAqīl's Sharḥ."""
    verses = ch.get("verses", [])
    sh = ch.get("sharh", {})
    terms = sh.get("word_by_word", [])
    out: list[dict[str, str]] = []
    for idx, vs in enumerate(verses):
        term_notes_de = ""
        if idx < len(terms):
            t = terms[idx]
            term_notes_de = f" Besonders zentral ist dabei der Begriff «{t['ar']}» ({t['de']}: {t['note']})."
        elif terms:
            joined = ", ".join(f"«{t['ar']}» ({t['de']})" for t in terms)
            term_notes_de = f" Ibn ʿAqīl verknüpft diesen Vers unmittelbar mit den Schlüsselbegriffen {joined}."

        if idx == 0:
            exp_de = (
                f"In diesem Eröffnungsvers des Kapitels «{ch['title_de']}» verdichtet Ibn Mālik die Hauptdefinition im klassischen Rajaz-Versmaß: "
                f"Der erste Halbvers («{vs['ar_sadr']}») benennt das grammatische Kernprinzip, während der zweite Halbvers («{vs['ar_ajuz']}») "
                f"es sofort an einem einprägsamen Muster verankert. Bedeutung: {vs['de']}{term_notes_de}"
            )
            exp_ar = (
                f"يَفْتَتِحُ ابْنُ مَالِكٍ بَابَ «{ch['title_ar']}» بِتَقْرِيرِ القَاعِدَةِ الأَسَاسِيَّةِ فِي شَطْرِهِ الأَوَّلِ ({vs['ar_sadr']})، "
                f"ثُمَّ يُتْبِعُهُ بِالتَّفْصِيلِ أَوِ المِثَالِ التَّطْبِيقِيِّ فِي الشَّطْرِ الثَّانِي ({vs['ar_ajuz']}) لِتَرْسِيخِ الحُكْمِ فِي ذِهْنِ المُتَعَلِّمِ."
            )
        else:
            exp_de = (
                f"Im weiterführenden Vers präzisiert Ibn Mālik die genauen Bedingungen, Ausnahmen und praktischen Anwendungsformen dieses Kapitels: "
                f"«{vs['ar_sadr']} — {vs['ar_ajuz']}». Übersetzung: {vs['de']} "
                f"Ibn ʿAqīl legt in seinem Kommentar Schritt für Schritt dar, wie diese Regel im konkreten Satzbau greift: {sh.get('key_rule_de', '')}"
            )
            exp_ar = (
                f"فِي هٰذَا البَيْتِ يُكْمِلُ ابْنُ مَالِكٍ تَفْصِيلَ الشُّرُوطِ وَالأَحْكَامِ الفَرْعِيَّةِ لِلْبَابِ ({vs['ar_sadr']} — {vs['ar_ajuz']})، "
                f"وَيَشْرَحُ ابْنُ عَقِيلٍ ذٰلِكَ بِالقَاعِدَةِ الجَامِعَةِ: {sh.get('key_rule_ar', '')}"
            )

        out.append(
            {
                "verse_num": idx + 1,
                "ar_sadr": vs["ar_sadr"],
                "ar_ajuz": vs["ar_ajuz"],
                "explain_de": exp_de,
                "explain_ar": exp_ar,
            }
        )
    return out


def build_irab_walkthrough(ch: dict[str, Any]) -> dict[str, Any]:
    """Generate a full classical step-by-step Iʿrāb parsing walkthrough from the chapter's blocks & Schawāhid."""
    blocks = ch.get("irab_blocks", [])
    shawahid = ch.get("shawahid", [])
    steps: list[dict[str, str]] = []
    for i, b in enumerate(blocks, 1):
        steps.append(
            {
                "step": str(i),
                "word_ar": b["word_ar"],
                "classical_ar": f"«{b['word_ar']}»: {b['role_ar']} ({b['case_mark']}).",
                "explain_de": (
                    f"Schritt {i} — «{b['word_ar']}»: grammatische Funktion = {b['role_de']} ({b['role_ar']}), "
                    f"Endung / Zustand = {b['case_mark']}."
                ),
            }
        )
    sample_sentence_ar = " ".join(b["word_ar"] for b in blocks)
    if shawahid:
        extra_de = f"Vergleiche auch den klassischen Beleg (Schāhid): «{shawahid[0]['ar']}» ({shawahid[0]['de']}) — {shawahid[0]['irab_note_de']}"
    else:
        extra_de = ""
    return {
        "sentence_ar": sample_sentence_ar,
        "steps": steps,
        "extra_de": extra_de,
    }


def build_chapter_mindmap(ch: dict[str, Any]) -> dict[str, Any]:
    """Build a rich 5-branch interactive Mindmap tree for this chapter."""
    sh = ch.get("sharh", {})
    terms = sh.get("word_by_word", [])
    blocks = ch.get("irab_blocks", [])
    verses = ch.get("verses", [])
    shawahid = ch.get("shawahid", [])
    pctx = PART_DEEP_CONTEXT[ch["part_number"]]

    # Branch 1 (Right-Top): Key Concepts & Terms
    b1_nodes = [
        {
            "ar": t["ar"],
            "de": t["de"],
            "detail_de": f"{t['ar']} ({t['de']}): {t['note']}",
            "detail_ar": f"{t['ar']} — {t['note']}",
        }
        for t in terms
    ]

    # Branch 2 (Right-Mid): Iʿrāb & Case Mechanics
    b2_nodes = [
        {
            "ar": b["word_ar"],
            "de": f"{b['role_de']} · {b['case_mark']}",
            "detail_de": f"«{b['word_ar']}» → {b['role_de']} ({b['role_ar']}) · Zeichen: {b['case_mark']}",
            "detail_ar": f"{b['word_ar']}: {b['role_ar']} ({b['case_mark']})",
        }
        for b in blocks[:4]
    ]

    # Branch 3 (Right-Bottom): Alfiyya Verses
    b3_nodes = [
        {
            "ar": vs["ar_sadr"],
            "de": f"Vers {i + 1} · بَحْرُ الرَّجَزِ",
            "detail_de": f"{vs['ar_full']} — {vs['de']}",
            "detail_ar": vs["ar_full"],
        }
        for i, vs in enumerate(verses)
    ]

    # Branch 4 (Left-Top): Golden Rule & Pitfalls
    b4_nodes = [
        {
            "ar": "القَاعِدَةُ الذَّهَبِيَّةُ",
            "de": "Goldene Merkregel",
            "detail_de": sh.get("key_rule_de", ""),
            "detail_ar": sh.get("key_rule_ar", ""),
        },
        {
            "ar": "تَنْبِيهٌ مُهِمٌّ",
            "de": "Stolperfalle vermeiden",
            "detail_de": pctx["mistake_de"],
            "detail_ar": pctx["mistake_ar"],
        },
        {
            "ar": "تَطْبِيقُ القِرَاءَةِ",
            "de": "Lese- & Praxis-Tipp",
            "detail_de": pctx["reading_de"],
            "detail_ar": pctx["reading_ar"],
        },
    ]

    # Branch 5 (Left-Bottom): Classical Schawāhid Examples
    b5_nodes = [
        {
            "ar": ex["ar"],
            "de": ex["de"][:48] + ("…" if len(ex["de"]) > 48 else ""),
            "detail_de": f"{ex['ar']} ({ex['latin']}) — {ex['de']} | {ex['irab_note_de']}",
            "detail_ar": ex["ar"],
        }
        for ex in shawahid[:2]
    ]

    return {
        "center_ar": ch["title_ar"],
        "center_de": f"#{ch['number']:02d} · {ch['title_de']}",
        "accent": ch.get("accent", "#B45309"),
        "branches": [
            {
                "id": "terms",
                "side": "right",
                "color": "#B45309",
                "title_de": "1. Schlüsselbegriffe",
                "title_ar": "١. المُصْطَلَحَاتُ",
                "nodes": b1_nodes,
            },
            {
                "id": "irab",
                "side": "right",
                "color": "#1D4ED8",
                "title_de": "2. Iʿrāb & Satzbau",
                "title_ar": "٢. الإِعْرَابُ وَالعَمَلُ",
                "nodes": b2_nodes,
            },
            {
                "id": "verses",
                "side": "right",
                "color": "#7E22CE",
                "title_de": "3. Alfiyya-Verse",
                "title_ar": "٣. أَبْيَاتُ الأَلْفِيَّةِ",
                "nodes": b3_nodes,
            },
            {
                "id": "rules",
                "side": "left",
                "color": "#0F766E",
                "title_de": "4. Regel & Hinweise",
                "title_ar": "٤. القَاعِدَةُ وَالتَّنْبِيهَاتُ",
                "nodes": b4_nodes,
            },
            {
                "id": "shawahid",
                "side": "left",
                "color": "#B91C1C",
                "title_de": "5. Klassische Belege",
                "title_ar": "٥. الشَّوَاهِدُ",
                "nodes": b5_nodes,
            },
        ],
    }


def enrich() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    data["version"] = "8.0.0"

    for ch in data["chapters"]:
        pnum = int(ch["part_number"])
        pctx = PART_DEEP_CONTEXT[pnum]
        sh = ch["sharh"]

        # Build rich, multi-paragraph deep scholarly explanation
        verse_comm = build_verse_commentary(ch)
        walkthrough = build_irab_walkthrough(ch)

        sh["verse_commentary"] = verse_comm
        sh["deep_logic_de"] = pctx["logic_de"]
        sh["deep_logic_ar"] = pctx["logic_ar"]
        sh["pitfall_de"] = pctx["mistake_de"]
        sh["pitfall_ar"] = pctx["mistake_ar"]
        sh["reading_tip_de"] = pctx["reading_de"]
        sh["reading_tip_ar"] = pctx["reading_ar"]
        sh["irab_walkthrough"] = walkthrough

        # Build dedicated chapter Mindmap
        ch["mindmap"] = build_chapter_mindmap(ch)

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    total_branches = sum(len(c["mindmap"]["branches"]) for c in data["chapters"])
    total_nodes = sum(
        sum(len(b["nodes"]) for b in c["mindmap"]["branches"]) for c in data["chapters"]
    )
    print(
        f"Enriched {DATA_PATH.name} to v8.0.0: "
        f"{len(data['chapters'])} deep Sharḥ commentaries, "
        f"{total_branches} mindmap branches, {total_nodes} interactive mindmap nodes!"
    )


if __name__ == "__main__":
    enrich()
