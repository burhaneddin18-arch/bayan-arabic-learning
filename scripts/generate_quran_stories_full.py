"""
OUTDATED word analysis: run scripts/build_quran_analysis.py afterwards, it replaces the word cards.

Generator for Bayan v12.0.0: ALL 30 Complete Quranic Stories — FULL 8-Scene Versions (240 Scenes).

Covers ALL 25 Quranic Prophets + 5 classic Quranic narratives (30 complete stories total),
each narrated in full chronological arc across 8 simple, vivid scenes (240 scenes total),
with per-word syntactic (Ibn ʿAqīl, Sībawaih, Ibn Hischām) & semantic (al-Chalīl ibn Aḥmad,
as-Suyūṭī, ar-Rāghib al-Iṣfahānī, al-Dschurdschānī, Ibn Manẓūr) scholarly analysis for EVERY word!
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT_PATH = ROOT / "app" / "data" / "arabic_quran_stories.json"

DIACRITICS_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")
PUNCT_RE = re.compile(r"[.,!?؟،:؛«»\"'()—\-]+")


def strip_word(w: str) -> str:
    return PUNCT_RE.sub("", DIACRITICS_RE.sub("", w)).strip()


# Reuse core scholarly lexicon from v11 generator + expand with rich classical citations
from scripts.generate_quran_stories import EXTRA_GLOSS as BASE_EXTRA_GLOSS
from scripts.generate_quran_stories import LEXICON as BASE_LEXICON
from scripts.generate_quran_stories import _analyze_word

EXTRA_WORDS_GLOSS: dict[str, tuple[str, str]] = {
    **BASE_EXTRA_GLOSS,
    "ابليس": ("Iblīs", "عَلَم"),
    "إبليس": ("Iblīs", "عَلَم"),
    "الملائكة": ("die Engel", "م-ل-ك"),
    "اسجدوا": ("verneigt euch!", "س-ج-د"),
    "فسجدوا": ("da verneigten sie sich", "س-ج-د"),
    "تكبر": ("war hochmütig", "ك-ب-ر"),
    "ورفض": ("und weigerte sich", "ر-ف-ض"),
    "وسوس": ("flüsterte ein", "و-س-و-س"),
    "الشيطان": ("der Satan", "ش-ط-ن"),
    "نادم": ("reuig", "ن-د-م"),
    "نادمين": ("reuig", "ن-د-م"),
    "كلمات": ("Worte", "ك-ل-م"),
    "التوبة": ("die Reue/Umkehr", "ت-و-ب"),
    "خليفة": ("Statthalter/Verwalter", "خ-ل-ف"),
    "الأرض": ("die Erde", "أ-ر-ض"),
    "بسلام": ("in Frieden", "س-ل-م"),
    "وهدى": ("und Rechtleitung", "ه-د-ي"),
    "الأخوين": ("die beiden Brüder", "أ-خ-و"),
    "أحدهما": ("einer von beiden", "أ-ح-د"),
    "الآخر": ("der andere", "أ-خ-ر"),
    "نفسا": ("eine Seele/einen Menschen", "ن-ف-س"),
    "الحياة": ("das Leben", "ح-ي-ي"),
    "أمانة": ("Anvertrautes Gut", "أ-م-ن"),
    "غالية": ("kostbar", "غ-ل-و"),
    "النجوم": ("die Sterne", "ن-ج-م"),
    "والأفلاك": ("und Himmelsbahnen", "ف-ل-ك"),
    "الكتابة": ("das Schreiben", "ك-ت-ب"),
    "بالقلم": ("mit der Feder", "ق-ل-م"),
    "والخياطة": ("und das Nähen", "خ-ي-ط"),
    "تسعمائة": ("neunhundert", "ت-س-ع"),
    "وخمسين": ("und fünfzig", "خ-م-س"),
    "سنة": ("Jahr(e)", "س-ن-و"),
    "عاما": ("Jahr(e)", "ع-و-م"),
    "السماء": ("der Himmel", "س-م-و"),
    "بالمطر": ("mit Regen", "م-ط-ر"),
    "الغزير": ("heftig/reichlich", "غ-ز-ر"),
    "والأرض": ("und die Erde", "أ-ر-ض"),
    "بالعيون": ("mit Quellen", "ع-ي-ن"),
    "زوجين": ("ein Paar", "ز-و-ج"),
    "اثنين": ("zwei", "ث-ن-ي"),
    "الحيوانات": ("die Tiere", "ح-ي-ي"),
    "ابنه": ("sein Sohn", "ب-ن-ي"),
    "اركب": ("steig ein!", "ر-ك-ب"),
    "معنا": ("mit uns", "ظَرْف"),
    "إرم": ("Iram (Stadt der Säulen)", "عَلَم"),
    "العماد": ("die hohen Säulen", "ع-م-د"),
    "سحابة": ("eine Wolke", "س-ح-ب"),
    "سوداء": ("schwarz/dunkel", "س-و-د"),
    "سبع": ("sieben", "س-ب-ع"),
    "ليال": ("Nächte", "ل-ي-ل"),
    "وثمانية": ("und acht", "ث-م-ن"),
    "أيام": ("Tage", "ي-و-م"),
    "الصخرة": ("der Felsen", "ص-خ-ر"),
    "شرب": ("Trinkanteil", "ش-ر-ب"),
    "ثلاثة": ("drei", "ث-ل-ث"),
    "الأصنام": ("die Götzen", "ص-ن-م"),
    "لا": ("nicht", "حَرْف"),
    "تسمع": ("hören", "س-م-ع"),
    "تنفع": ("nützen", "ن-ف-ع"),
    "الملك": ("der König", "م-ل-ك"),
    "الظالم": ("der ungerechte", "ظ-ل-م"),
    "يأتي": ("bringt hervor", "أ-ت-ي"),
    "بالشمس": ("die Sonne", "ش-م-س"),
    "المشرق": ("Osten", "ش-ر-ق"),
    "المغرب": ("Westen", "غ-ر-ب"),
    "فبهت": ("da verstummte er", "ب-ه-ت"),
    "هاجر": ("Hādschar", "عَلَم"),
    "سبع": ("sieben", "س-ب-ع"),
    "مرات": ("Mal", "م-ر-ر"),
    "القوافل": ("die Karawanen", "ق-ف-ل"),
    "الفداء": ("die Auslösung/Rettung", "ف-د-ي"),
    "العظيم": ("gewaltig/groß", "ع-ظ-م"),
    "القميص": ("das Hemd", "ق-م-ص"),
    "ريح": ("Duft", "ر-و-ح"),
    "قافلة": ("eine Karawane", "ق-ف-ل"),
    "السجن": ("das Gefängnis", "س-ج-ن"),
    "بقرات": ("Kühe", "ب-ق-ر"),
    "سمان": ("fette/wohlgenährte", "س-م-ن"),
    "عجاف": ("magere", "ع-ج-ف"),
    "سنوات": ("Jahre", "س-ن-و"),
    "الخصب": ("Fruchtbarkeit", "خ-ص-ب"),
    "والجفاف": ("und Dürre", "ج-ف-ف"),
    "القمح": ("der Weizen", "ق-م-ح"),
    "زوجته": ("seine Ehefrau", "ز-و-ج"),
    "الوفية": ("die treue", "و-ف-ي"),
    "اركض": ("stampfe/schlage!", "ر-ك-ض"),
    "برجلك": ("mit deinem Fuß", "ر-ج-ل"),
    "مغتسل": ("Badewasser", "غ-س-ل"),
    "وشراب": ("und Trank", "ش-ر-ب"),
    "قصر": ("Palast", "ق-ص-ر"),
    "ابنتي": ("die beiden Töchter", "ب-ن-ي"),
    "سقى": ("tränkte", "س-ق-ي"),
    "لهما": ("für sie beide", "حَرْف"),
    "أغنامهما": ("ihre Schafe", "غ-ن-م"),
    "اليد": ("die Hand", "ي-د-ي"),
    "البيضاء": ("strahlend weiß", "ب-ي-ض"),
    "الحوت": ("der Fisch/Wal", "ح-و-ت"),
    "خرق": ("beschädigte/löcherte", "خ-ر-ق"),
    "الكنز": ("der Schatz", "ك-ن-ز"),
    "طالوت": ("Ṭālūt (Saul)", "عَلَم"),
    "النهر": ("der Fluss", "ن-ه-ر"),
    "الدرع": ("der Panzer/Schutz", "د-ر-ع"),
    "وادي": ("Tal", "و-د-ي"),
    "النمل": ("die Ameisen", "ن-م-ل"),
    "رسالة": ("ein Brief/Botschaft", "ر-س-ل"),
    "بلقيس": ("Königin Bilqīs", "عَلَم"),
    "الزجاج": ("das Kristallglas", "ز-ج-ج"),
    "نينوى": ("Ninive", "عَلَم"),
    "القرعة": ("das Los", "ق-ر-ع"),
    "شجرة": ("ein Baum/Ranke", "ش-ج-ر"),
    "اليقطين": ("der Kürbis/Kalebassenstrauch", "ي-ق-ط-ن"),
    "ذو": ("Besitzer/Mann", "ذ-و"),
    "الكفل": ("Dhū l-Kifl", "ك-ف-ل"),
    "الغضب": ("der Zorn", "غ-ض-ب"),
    "العهد": ("das Versprechen", "ع-ه-د"),
    "بالليل": ("in der Nacht", "ل-ي-ل"),
    "وبالنهار": ("und am Tag", "ن-ه-ر"),
    "فاكهة": ("Früchte", "ف-ك-ه"),
    "الصيف": ("der Sommer", "ص-ي-ف"),
    "والشتاء": ("und der Winter", "ش-ت-و"),
    "ثلاث": ("drei", "ث-ل-ث"),
    "صمتا": ("schweigend", "ص-م-ت"),
    "رطبا": ("frische Datteln", "ر-ط-ب"),
    "جنيا": ("reif/frisch", "ج-ن-ي"),
    "الأكمه": ("der Blindgeborene", "ك-م-ه"),
    "والأبرص": ("und der Aussätzige", "ب-ر-ص"),
    "دراهم": ("Silbermünzen", "د-ر-ه-م"),
    "المدينة": ("die Stadt", "م-د-ن"),
    "القرية": ("das Dorf/die Stadt", "ق-ر-ي"),
    "بستانين": ("zwei Gärten", "ب-س-ت-ن"),
    "الأعناب": ("Weintrauben", "ع-ن-ب"),
    "والنخيل": ("und Dattelpalmen", "ن-خ-ل"),
    "ما": ("was", "حَرْف"),
    "شاء": ("wollte", "ش-ي-أ"),
    "صاحبه": ("sein Gefährte", "ص-ح-ب"),
    "الفقير": ("der Arme", "ف-ق-ر"),
    "المؤمن": ("der Gläubige", "أ-م-ن"),
    "غروره": ("sein Hochmut", "غ-ر-ر"),
    "أثمر": ("trug Früchte", "ث-م-ر"),
    "الأب": ("der Vater", "أ-ب-و"),
    "الكريم": ("großzügig", "ك-ر-م"),
    "المساكين": ("die Bedürftigen", "س-ك-ن"),
    "الأبناء": ("die Söhne", "ب-ن-ي"),
    "سرا": ("heimlich", "س-ر-ر"),
    "الصبح": ("der Morgen", "ص-ب-ح"),
    "رمادا": ("Asche/dürr", "ر-م-د"),
    "أوسطهم": ("der vernünftigste von ihnen", "و-س-ط"),
    "عزير": ("ʿUzair", "عَلَم"),
    "مائة": ("hundert", "م-أ-ي"),
    "عام": ("Jahr(e)", "ع-و-م"),
    "طعامه": ("seine Speise", "ط-ع-م"),
    "وشرابه": ("und sein Trank", "ش-ر-ب"),
    "طازجا": ("frisch", "ط-ز-ج"),
    "حماره": ("sein Esel", "ح-م-ر"),
    "آسية": ("Königin Āsiya", "عَلَم"),
    "بيتا": ("ein Haus", "ب-ي-ت"),
    "عندك": ("bei Dir", "ع-ن-د"),
    "أبرهة": ("Abraha", "عَلَم"),
    "عبد": ("ʿAbd (Diener)", "ع-ب-د"),
    "المطلب": ("al-Muṭṭalib", "ط-ل-ب"),
    "برك": ("kniete nieder", "ب-ر-ك"),
    "الفيل": ("der Elefant", "ف-ي-ل"),
    "حبة": ("ein Korn", "ح-ب-ب"),
    "خردل": ("Senfkorn", "خ-ر-د-ل"),
    "خاشعا": ("demütig", "خ-ش-ع"),
    "متواضعا": ("bescheiden", "و-ض-ع"),
    "بالحسنى": ("auf die schönste Weise", "ح-س-ن"),
    "وبدأ": ("und begann", "ب-د-أ"),
    "توقف": ("hielt an", "و-ق-ف"),
    "أمام": ("vor", "أ-م-م"),
    "فشكر": ("so dankte er", "ش-ك-ر"),
    "وشكرا": ("und Dank", "ش-ك-ر"),
    "فأصبح": ("da wurde", "ص-ب-ح"),
    "وعاش": ("und lebte", "ع-ي-ش"),
    "وسجد": ("und verneigte sich", "س-ج-د"),
    "ودخل": ("und trat ein", "د-خ-ل"),
    "وخرج": ("und zog hinaus", "خ-ر-ج"),
    "فعرف": ("da erkannte er", "ع-ر-ف"),
    "فعلم": ("da wusste er", "ع-ل-م"),
    "فدعا": ("da betete er", "د-ع-و"),
    "فأجاب": ("da antwortete", "ج-و-ب"),
    "فنجا": ("so entkam er", "ن-ج-و"),
    "ونزل": ("und stieg herab", "ن-ز-ل"),
    "وصبر": ("und war geduldig", "ص-ب-ر"),
    "فأرسل": ("da sandte Er", "ر-س-ل"),
    "فشكروا": ("da dankten sie", "ش-ك-ر"),
    "فتابوا": ("da kehrten sie reuig um", "ت-و-ب"),
    "فأمر": ("da befahl", "أ-م-ر"),
    "أمر": ("befahl", "أ-م-ر"),
    "رفض": ("weigerte sich", "ر-ف-ض"),
    "طرد": ("wurde verstoßen", "ط-ر-د"),
    "غضب": ("wurde zornig", "غ-ض-ب"),
    "بنى": ("erbaute", "ب-ن-ي"),
    "رفع": ("erhob", "ر-ف-ع"),
    "نزل": ("kam herab", "ن-ز-ل"),
    "سأل": ("fragte/bat", "س-أ-ل"),
    "أجاب": ("antwortete", "ج-و-ب"),
    "دخل": ("trat ein", "د-خ-ل"),
    "رجع": ("kehrte zurück", "ر-ج-ع"),
    "وصل": ("erreichte", "و-ص-ل"),
    "سمع": ("hörte", "س-م-ع"),
    "رأى": ("sah", "ر-أ-ي"),
    "وجد": ("fand", "و-ج-د"),
    "كتب": ("schrieb", "ك-ت-ب"),
    "فتح": ("öffnete", "ف-ت-ح"),
    "أعطى": ("gab", "ع-ط-و"),
    "شكر": ("dankte", "ش-ك-ر"),
    "سجد": ("verneigte sich", "س-ج-د"),
    "بكى": ("weinte", "ب-ك-ي"),
    "فرح": ("freute sich", "ف-ر-ح"),
    "نجا": ("entkam", "ن-ج-و"),
    "مر": ("ging vorbei", "م-ر-ر"),
    "نام": ("schlief", "ن-و-م"),
    "استيقظ": ("erwachte", "ي-ق-ظ"),
    "وقف": ("stand auf", "و-ق-ف"),
    "سار": ("zog los", "س-ي-ر"),
    "حمل": ("trug", "ح-م-ل"),
    "جمع": ("sammelte", "ج-م-ع"),
    "حكم": ("richtete/herrschte", "ح-ك-م"),
    "أصلح": ("besserte aus", "ص-ل-ح"),
    "حمى": ("beschützte", "ح-م-ي"),
    "أضاء": ("erleuchtete", "ض-و-أ"),
    "تذكر": ("erinnerte sich", "ذ-ك-ر"),
    "فكر": ("dachte nach", "ف-ك-ر"),
    "تعلم": ("lernte", "ع-ل-م"),
    "تواضع": ("war bescheiden", "و-ض-ع"),
    "تعاون": ("arbeitete zusammen", "ع-و-ن"),
    "اعتذر": ("entschuldigte sich", "ع-ذ-ر"),
    "القرآن": ("der Koran", "ق-ر-أ"),
    "الإنسان": ("der Mensch", "أ-ن-س"),
    "الحق": ("die Wahrheit", "ح-ق-ق"),
    "الباطل": ("das Falsche", "ب-ط-ل"),
    "النور": ("das Licht", "ن-و-ر"),
    "الظلام": ("die Dunkelheit", "ظ-ل-م"),
    "الخير": ("das Gute", "خ-ي-ر"),
    "الشر": ("das Böse", "ش-ر-ر"),
    "القلب": ("das Herz", "ق-ل-ب"),
    "القلوب": ("die Herzen", "ق-ل-ب"),
    "اليدين": ("die beiden Hände", "ي-د-ي"),
    "العيون": ("die Augen/Quellen", "ع-ي-ن"),
    "البحر": ("das Meer", "ب-ح-ر"),
    "الماء": ("das Wasser", "م-و-ه"),
    "الليل": ("die Nacht", "ل-ي-ل"),
    "النهار": ("der Tag", "ن-ه-ر"),
    "الفجر": ("die Morgendämmerung", "ف-ج-ر"),
    "الصباح": ("der Morgen", "ص-ب-ح"),
    "المساء": ("der Abend", "م-س-و"),
    "اليوم": ("der Tag/heute", "ي-و-م"),
    "كل": ("jeder/alles", "ك-ل-ل"),
    "جميع": ("alle", "ج-م-ع"),
    "كثير": ("viel", "ك-ث-ر"),
    "قليل": ("wenig", "ق-ل-ل"),
    "عظيم": ("gewaltig", "ع-ظ-م"),
    "كريم": ("edel/großzügig", "ك-ر-م"),
    "جميل": ("schön", "ج-م-ل"),
    "صادق": ("wahrhaftig", "ص-د-ق"),
    "أمين": ("vertrauenswürdig", "أ-م-ن"),
    "حكيم": ("weise", "ح-ك-م"),
    "عادل": ("gerecht", "ع-د-ل"),
    "رحيم": ("barmherzig", "ر-ح-م"),
    "قوي": ("stark", "ق-و-ي"),
    "ضعيف": ("schwach", "ض-ع-ف"),
    "فقير": ("arm", "ف-ق-ر"),
    "غني": ("reich", "غ-ن-ي"),
    "جديد": ("neu", "ج-د-د"),
    "قديم": ("alt", "ق-د-م"),
    "طويل": ("lang", "ط-و-ل"),
    "صغير": ("klein", "ص-غ-ر"),
    "كبير": ("groß", "ك-ب-ر"),
    "بارد": ("kühl", "ب-ر-د"),
    "صاف": ("klar/rein", "ص-ف-و"),
    "ثابت": ("standhaft", "ث-ب-ت"),
    "هادئ": ("ruhig", "ه-د-أ"),
    "مؤمن": ("gläubig", "أ-م-ن"),
    "صالح": ("rechtschaffen", "ص-ل-ح"),
    "ظالم": ("ungerecht", "ظ-ل-م"),
    "سالم": ("unversehrt", "س-ل-م"),
    "سعيد": ("glücklich", "س-ع-د"),
    "حزين": ("traurig", "ح-ز-ن"),
    "أبواب": ("Tore", "ب-و-ب"),
    "الأخلاق": ("der Charakter / die Ethik", "خ-ل-ق"),
    "الأدب": ("Anstand / Höflichkeit", "أ-د-ب"),
    "الأنبياء": ("die Propheten", "ن-ب-أ"),
    "البقاء": ("das Bleiben / Standhalten", "ب-ق-ي"),
    "التسبيح": ("der Lobpreis Gottes", "س-ب-ح"),
    "الجفاف": ("die Dürre", "ج-ف-ف"),
    "الحقيقية": ("die wahre", "ح-ق-ق"),
    "الشباب": ("die Jugend", "ش-ب-ب"),
    "الظالمون": ("die Ungerechten", "ظ-ل-م"),
    "الفرج": ("die Erleichterung", "ف-ر-ج"),
    "القائد": ("der Anführer", "ق-و-د"),
    "المستحيل": ("das Unmögliche", "ح-و-ل"),
    "الميزان": ("die Waage", "و-ز-ن"),
    "الناصرون": ("die Helfer", "ن-ص-ر"),
    "النصر": ("der Sieg", "ن-ص-ر"),
    "الهداية": ("die Rechtleitung", "ه-د-ي"),
    "الوالدين": ("die beiden Eltern", "و-ل-د"),
    "بالخطإ": ("den Fehler", "خ-ط-أ"),
    "تجلب": ("bringt", "ج-ل-ب"),
    "تستخدم": ("wird verwendet", "خ-د-م"),
    "حية": ("lebendig", "ح-ي-ي"),
    "ذي": ("des Besitzers / Dhū", "ذ-و"),
    "زينة": ("Schmuck / Zierde", "ز-ي-ن"),
    "سالما": ("unversehrt", "س-ل-م"),
    "سلام": ("Friede", "س-ل-م"),
    "شفاء": ("Heilung", "ش-ف-ي"),
    "ضيق": ("Enge / Bedrängnis", "ض-ي-ق"),
    "عليم": ("Allwissend", "ع-ل-م"),
    "عليه": ("auf ihm", "حَرْف"),
    "فرج": ("Erleichterung", "ف-ر-ج"),
    "قصة": ("Geschichte", "ق-ص-ص"),
    "قل": ("sprich!", "ق-و-ل"),
    "قلب": ("Herz", "ق-ل-ب"),
    "كيد": ("List / Plan", "ك-ي-د"),
    "لحماية": ("zum Schutz", "ح-م-ي"),
    "للمجتمع": ("für die Gesellschaft", "ج-م-ع"),
    "للناس": ("für die Menschen", "أ-ن-س"),
    "مفتاح": ("Schlüssel", "ف-ت-ح"),
    "نور": ("Licht", "ن-و-ر"),
    "واضحا": ("deutlich", "و-ض-ح"),
    "والإحسان": ("und Güte / Wohltun", "ح-س-ن"),
    "والاعتراف": ("und Eingeständnis", "ع-ر-ف"),
    "والتعاون": ("und Zusammenarbeit", "ع-و-ن"),
    "والحكم": ("und gerechtes Urteilen", "ح-ك-م"),
    "والسد": ("und der Schutzwall", "س-د-د"),
    "والنملة": ("und die Ameise", "ن-م-ل"),
    "وحماية": ("und Schutz", "ح-م-ي"),
    "وخفض": ("und Senken/Mäßigen", "خ-ف-ض"),
    "وسلام": ("und Friede", "س-ل-م"),
    "وصايا": ("Ratschläge / Vermächtnis", "و-ص-ي"),
    "ولو": ("selbst wenn", "حَرْف"),
    "ويرد": ("und wehrt ab", "ر-د-د"),
    "يجلب": ("bringt", "ج-ل-ب"),
    "يحفظ": ("beschützt", "ح-ف-ظ"),
    "يحفظه": ("beschützt ihn", "ح-ف-ظ"),
    "يرحم": ("erbarmt sich", "ر-ح-م"),
    "يعرف": ("kennt", "ع-ر-ف"),
    "يفتحان": ("öffnen beide", "ف-ت-ح"),
    "يوم": ("Tag", "ي-و-م"),
}


# ------------------------------------------------------------------ ALL 30 FULL QURANIC STORIES (8 SCENES EACH = 240 SCENES!)
# Each scene tuple: (ar, latin, de, title_de, backdrop_style, ambient_fx, gloss_map)
# backdrop_style: garden_palace, cosmos_dawn, desert_gold, ark_storm, sacred_kaaba, fire_sanctuary,
#                 egypt_palace, parted_sea, deep_ocean, sunlit_cave, mountain_fortress, oasis_valley,
#                 market_arch, crystal_court, quiet_ruins, emerald_orchard
# ambient_fx: sunbeams, fireflies, stars, rain_waves, embers_petals, bubbles, birds, snow_mist, dust_motes

FULL_STORIES: list[dict[str, Any]] = [
    {
        "id": "q01_adam",
        "number": 1,
        "title_ar": "قِصَّةُ آدَمَ عَلَيْهِ السَّلَامُ",
        "title_de": "Prophet Ādam — Schöpfung, Paradies & Reue",
        "surah_ref": "Sura al-Baqara (2:30–39) · al-Aʿrāf (7:11–25)",
        "category_de": "Anfang der Schöpfung",
        "category_ar": "بِدَايَةُ الخَلْقِ",
        "moral_ar": "العِلْمُ وَالتَّوَاضُعُ وَالتَّوْبَةُ الصَّادِقَةُ تَرْفَعُ الإِنْسَانَ دَائِمًا.",
        "moral_de": "Wissen, Demut und aufrichtige Rückkehr zu Gott erheben den Menschen nach jedem Fehler neu.",
        "scenes": [
            ("أَخْبَرَ اللّٰهُ المَلَائِكَةَ أَنَّهُ جَاعِلٌ فِي الأَرْضِ خَلِيفَةً يُعَمِّرُهَا بِالخَيْرِ.", "Achbara llāhu l-malāʾikata annahu dschāʿilun fī l-arḍi chalīfatan yuʿammiruhā bi-l-chairi.", "Gott kündigte den Engeln an, dass Er auf der Erde einen verantwortlichen Verwalter (Chalīfa) erschafft, der sie mit Gutem belebt.", "1 · Ankündigung an die Engel", "cosmos_dawn", "sunbeams", {"أخبر": ("kündigte an", "خ-ب-ر"), "أنه": ("dass Er", "أ-ن-ن"), "جاعل": ("einsetzend", "ج-ع-ل"), "يعمرها": ("belebt/erbaut sie", "ع-م-ر"), "بالخير": ("mit Gutem", "خ-ي-ر")}),
            ("خَلَقَ اللّٰهُ آدَمَ مِنْ طِينٍ وَنَفَخَ فِيهِ مِنْ رُوحِهِ وَكَرَّمَهُ بِالعَقْلِ.", "Chalaqa llāhu Ādama min ṭīnin wa-nafacha fīhi min rūḥihi wa-karramahu bi-l-ʿaqli.", "Gott formte Ādam aus Erde, hauchte ihm Leben ein und ehrte ihn mit Verstand und Würde.", "2 · Erschaffung des ersten Menschen", "cosmos_dawn", "dust_motes", {"طين": ("Ton/Erde", "ط-ي-ن"), "ونفخ": ("und hauchte ein", "ن-ف-خ"), "فيه": ("in ihn", "حَرْف"), "روحه": ("Seinem Geist/Leben", "ر-و-ح"), "وكرمه": ("und ehrte ihn", "ك-ر-م"), "بالعقل": ("mit Verstand", "ع-ق-ل")}),
            ("عَلَّمَ اللّٰهُ آدَمَ الأَسْمَاءَ كُلَّهَا فَأَظْهَرَ اللّٰهُ فَضْلَ العِلْمِ أَمَامَ المَلَائِكَةِ.", "ʿAllama llāhu Ādama l-asmāʾa kullahā fa-aẓhara llāhu faḍla l-ʿilmi amāma l-malāʾikati.", "Gott lehrte Ādam die Namen aller Dinge und zeigte den Engeln den hohen Rang des Wissens.", "3 · Das Geschenk der Sprache & Namen", "garden_palace", "sunbeams", {"كلها": ("sie alle", "ك-ل-ل"), "فأظهر": ("so zeigte Er", "ظ-ه-ر"), "فضل": ("Vorzug/Rang", "ف-ض-ل")}),
            ("أَمَرَ اللّٰهُ المَلَائِكَةَ بِالسُّجُودِ تَكْرِيمًا لِآدَمَ فَسَجَدُوا جَمِيعًا إِلَّا إِبْلِيسَ تَكَبَّرَ.", "Amara llāhu l-malāʾikata bi-s-sudschūdi takrīman li-Ādama fa-sadschadū dschamīʿan illā Iblīsa takabbara.", "Gott befahl den Engeln eine ehrerbietige Verneigung vor Ādam — alle gehorchten außer Iblīs, der hochmütig verweigerte.", "4 · Gehorsam der Engel & Hochmut von Iblīs", "cosmos_dawn", "embers_petals", {"بالسجود": ("zur Verneigung", "س-ج-د"), "تكريما": ("zur Ehrung", "ك-ر-م"), "لآدم": ("für Ādam", "أ-د-م"), "إلا": ("außer", "حَرْف")}),
            ("سَكَنَ آدَمُ وَزَوْجُهُ حَوَّاءُ فِي الجَنَّةِ الوَاسِعَةِ بِنَعِيمٍ وَسَلَامٍ وَطُمَأْنِينَةٍ.", "Sakana Ādamu wa-zawdschuhu Ḥawwāʾu fī l-dschannati l-wāsiʿati bi-naʿīmin wa-salāmin wa-ṭumaʾnīnatin.", "Ādam und seine Gefährtin Hawwāʾ lebten im weiten Paradiesgarten in Frieden, Fülle und Geborgenheit.", "5 · Frieden im Paradiesgarten", "emerald_orchard", "fireflies", {"سكن": ("wohnte", "س-ك-ن"), "وزوجه": ("und seine Gefährtin", "ز-و-ج"), "حواء": ("Hawwāʾ (Eva)", "ح-ي-ي"), "الواسعة": ("weit/geräumig", "و-س-ع"), "بنعيم": ("in Fülle", "ن-ع-م"), "وطمأنينة": ("und innerer Ruhe", "ط-م-أ-ن")}),
            ("وَسْوَسَ الشَّيْطَانُ لَهُمَا فَنَسِيَا الوَصِيَّةَ وَأَكَلَا مِنَ الشَّجَرَةِ المَمْنُوعَةِ.", "Waswasa sch-schayṭānu lahumā fa-nasiyā l-waṣiyyata wa-akalā mina sch-schadscharati l-mamnūʿati.", "Der Versucher flüsterte ihnen Zweifel ein, sodass sie das Gebot vergaßen und vom verbotenen Baum kosteten.", "6 · Die Einflüsterung & der Baum", "emerald_orchard", "dust_motes", {"فنسيا": ("da vergaßen beide", "ن-س-ي"), "الوصية": ("das Gebot", "و-ص-ي"), "وأكلا": ("und aßen", "أ-ك-ل"), "الشجرة": ("der Baum", "ش-ج-ر"), "الممنوعة": ("der verbotene", "م-ن-ع")}),
            ("شَعَرَ آدَمُ وَحَوَّاءُ بِالنَّدَمِ فَتَلَقَّى آدَمُ مِنْ رَبِّهِ كَلِمَاتِ التَّوْبَةِ الصَّادِقَةِ.", "Schaʿara Ādamu wa-Ḥawwāʾu bi-n-nadami fa-talaqqā Ādamu min rabbihi kalimāti t-tawbati ṣ-ṣādiqati.", "Sofort fühlten Ādam und Hawwāʾ tiefe Reue — und Gott lehrte Ādam selbst die Worte der aufrichtigen Umkehr.", "7 · Worte der aufrichtigen Umkehr", "garden_palace", "sunbeams", {"شعر": ("fühlte", "ش-ع-ر"), "وحواء": ("und Hawwāʾ", "ح-ي-ي"), "بالندم": ("Reue", "ن-د-م"), "فتلقى": ("so empfing er", "ل-ق-ي"), "الصادقة": ("aufrichtig", "ص-د-ق")}),
            ("قَبِلَ اللّٰهُ تَوْبَتَهُمَا وَأَهْبَطَهُمَا إِلَى الأَرْضِ بِالرَّحْمَةِ لِتَبْدَأَ رِحْلَةُ الإِنْسَانِ وَالهِدَايَةِ.", "Qabila llāhu tawbatahumā wa-ahbaṭahumā ilā l-arḍi bi-r-raḥmati li-tabdaʾa riḥlatu l-insāni wa-l-hidāyati.", "Gott vergab ihnen barmherzig und sandte sie auf die Erde, wo die Reise der Menschheit im Licht der Rechtleitung begann.", "8 · Beginn auf Erden mit Barmherzigkeit", "oasis_valley", "birds", {"قبل": ("nahm an", "ق-ب-ل"), "توبتهما": ("beider Reue", "ت-و-ب"), "وأهبطهما": ("und sandte beide herab", "ه-ب-ط"), "لتبدأ": ("damit beginnt", "ب-د-أ"), "رحلة": ("Reise", "ر-ح-ل"), "والهداية": ("und Rechtleitung", "ه-د-ي")}),
        ],
    },
    {
        "id": "q02_habil_qabil",
        "number": 2,
        "title_ar": "قِصَّةُ هَابِيلَ وَقَابِيلَ",
        "title_de": "Hābīl & Qābīl — Die Gabe, der Neid & der Rabe",
        "surah_ref": "Sura al-Māʾida (5:27–32)",
        "category_de": "Anfang der Schöpfung",
        "category_ar": "بِدَايَةُ الخَلْقِ",
        "moral_ar": "مَنْ أَحْيَا نَفْسًا فَكَأَنَّمَا أَحْيَا النَّاسَ جَمِيعًا.",
        "moral_de": "Wer ein einziges Menschenleben rettet, dem wird es angerechnet, als hätte er die ganze Menschheit gerettet.",
        "scenes": [
            ("عَاشَ ابْنَا آدَمَ هَابِيلُ وَقَابِيلُ فِي أَوَّلِ أُسْرَةٍ عَلَى وَجْهِ الأَرْضِ.", "ʿĀscha bnā Ādama Hābīlu wa-Qābīlu fī awwali usratin ʿalā wadschhi l-arḍi.", "Ādams Söhne Hābīl und Qābīl lebten in der ersten menschlichen Familie auf der Erde.", "1 · Die beiden Brüder", "oasis_valley", "sunbeams", {"عاش": ("lebte", "ع-ي-ش"), "ابنا": ("die beiden Söhne", "ب-ن-ي"), "هابيل": ("Hābīl (Abel)", "عَلَم"), "وقابيل": ("und Qābīl (Kain)", "عَلَم"), "أول": ("erste", "أ-و-ل"), "أسرة": ("Familie", "أ-س-ر"), "وجه": ("Antlitz/Oberfläche", "و-ج-ه")}),
            ("قَدَّمَ كُلُّ وَاحِدٍ مِنْهُمَا قُرْبَانًا لِلّٰهِ فَأَخْلَصَ هَابِيلُ النِّيَّةَ وَأَحْسَنَ الاِخْتِيَارَ.", "Qaddama kullu wāḥidin minhumā qurbānan li-llāhi fa-achlaṣa Hābīlu n-niyyata wa-aḥsana l-ichtiyāra.", "Beide brachten Gott eine Gabe dar: Hābīl gab das Beste mit reinem, aufrichtigem Herzen.", "2 · Zwei Gaben unter dem Himmel", "desert_gold", "dust_motes", {"قدم": ("brachte dar", "ق-د-م"), "واحد": ("einzelner", "و-ح-د"), "منهما": ("von beiden", "حَرْف"), "قربانا": ("eine Gabe", "ق-ر-ب"), "فأخلص": ("so war aufrichtig", "خ-ل-ص"), "النية": ("die Absicht", "ن-و-ي"), "وأحسن": ("und machte schön", "ح-س-ن"), "الاختيار": ("die Wahl", "خ-ي-ر")}),
            ("تَقَبَّلَ اللّٰهُ مِنْ هَابِيلَ لِأَنَّ اللّٰهَ إِنَّمَا يَتَقَبَّلُ مِنَ المُتَّقِينَ الصَّادِقِينَ.", "Taqabbala llāhu min Hābīla li-anna llāha innamā yataqabbalu mina l-muttaqīna ṣ-ṣādiqīna.", "Gott nahm Hābīls Gabe an, denn Gott nimmt Taten allein von den Aufrichtigen und Gottesfürchtigen an.", "3 · Annahme der Aufrichtigkeit", "cosmos_dawn", "sunbeams", {"تقبل": ("nahm an", "ق-ب-ل"), "إنما": ("nur/allein", "حَرْف"), "يتقبل": ("nimmt an", "ق-ب-ل"), "المتقين": ("die Gottesfürchtigen", "و-ق-ي")}),
            ("اِمْتَلَأَ قَلْبُ قَابِيلَ بِالحَسَدِ وَالغَضَبِ وَهَدَّدَ أَخَاهُ الطَّيِّبَ بِدُونِ ذَنْبٍ.", "Imtalaʾa qalbu Qābīla bi-l-ḥasadi wa-l-ghaḍabi wa-haddada achāhu ṭ-ṭayyiba bi-dūni dhanbin.", "Qābīls Herz füllte sich mit Neid und Zorn, sodass er seinem gütigen Bruder grundlos drohte.", "4 · Dunkle Wolken des Neides", "ark_storm", "dust_motes", {"امتلأ": ("füllte sich", "م-ل-أ"), "قابيل": ("Qābīl", "عَلَم"), "بالحسد": ("mit Neid", "ح-س-د"), "والغضب": ("und Zorn", "غ-ض-ب"), "وهدد": ("und drohte", "ه-د-د"), "الطيب": ("der Gütige", "ط-ي-ب"), "بدون": ("ohne", "د-و-ن"), "ذنب": ("Schuld", "ذ-ن-ب")}),
            ("أَجَابَ هَابِيلُ بِهُدُوءٍ وَشَجَاعَةٍ إِنِّي أَخَافُ اللّٰهَ رَبَّ العَالَمِينَ وَلَا أَرُدُّ الأَذَى.", "Adschāba Hābīlu bi-hudūʾin wa-schadschāʿatin innī achāfu llāha rabba l-ʿālamīna wa-lā aruddu l-adhā.", "Hābīl erwiderte ruhig und mutig: ‚Ich fürchte Gott, den Herrn der Welten, und erwidere Gewalt nicht mit Gewalt.‘", "5 · Hābīls friedliche Größe", "oasis_valley", "sunbeams", {"بهدوء": ("ruhig", "ه-د-أ"), "وشجاعة": ("und Mut", "ش-ج-ع"), "إني": ("wahrlich ich", "أ-ن-ن"), "أخاف": ("fürchte", "خ-و-ف"), "العالمين": ("der Welten", "ع-ل-م"), "أرد": ("erwidere", "ر-د-د"), "الأذى": ("Schaden/Gewalt", "أ-ذ-ي")}),
            ("طَوَّعَتْ لِقَابِيلَ نَفْسُهُ الظُّلْمَ فَوَقَعَ فِي خَطَإٍ كَبِيرٍ وَحَارَ بَعْدَ فِعْلَتِهِ.", "Ṭawwaʿat li-Qābīla nafsuhu ẓ-ẓulma fa-waqaʿa fī chaṭaʾin kabīrin wa-ḥāra baʿda fiʿlatihi.", "Qābīl gab seinem Zorn nach, beging das große Unrecht und stand danach völlig ratlos da.", "6 · Ratlosigkeit nach der Tat", "quiet_ruins", "dust_motes", {"طوعت": ("verleitete", "ط-و-ع"), "لقابيل": ("den Qābīl", "عَلَم"), "نفسه": ("seine Seele", "ن-ف-س"), "الظلم": ("das Unrecht", "ظ-ل-م"), "فوقع": ("so fiel er", "و-ق-ع"), "خطإ": ("Fehler/Unrecht", "خ-ط-أ"), "وحار": ("und war ratlos", "ح-ي-ر"), "فعلته": ("seiner Tat", "ف-ع-ل")}),
            ("بَعَثَ اللّٰهُ غُرَابًا يَبْحَثُ فِي الأَرْضِ فَعَلَّمَهُ كَيْفَ يَسْتُرُ أَخَاهُ فَبَكَى نَادِمًا.", "Baʿatha llāhu ghurāban yabḥathu fī l-arḍi fa-ʿallamahu kayfa yasturu achāhu fa-bakā nādiman.", "Gott sandte einen Raben, der in der Erde scharrte und ihm zeigte, wie man bestattet — da weinte Qābīl voller Reue.", "7 · Der Rabe zeigt den Weg", "quiet_ruins", "birds", {"بعث": ("sandte", "ب-ع-ث"), "غرابا": ("einen Raben", "غ-ر-ب"), "يبحث": ("scharrt/sucht", "ب-ح-ث"), "فعلمه": ("so lehrte er ihn", "ع-ل-م"), "كيف": ("wie", "ك-ي-ف"), "يستر": ("bedeckt/bestattet", "س-ت-ر"), "فبكى": ("da weinte er", "ب-ك-ي"), "نادما": ("reuig", "ن-د-م")}),
            ("جَعَلَ اللّٰهُ القِصَّةَ دَرْسًا خَالِدًا أَنَّ حِفْظَ حَيَاةِ إِنْسَانٍ كَإِحْيَاءِ البَشَرِيَّةِ جَمِيعًا.", "Dschaʿala llāhu l-qiṣṣata darsan chālidan anna ḥifẓa ḥayāti insānin ka-iḥyāʾi l-baschariyyati dschamīʿan.", "Gott machte diese Geschichte zu einem ewigen Gesetz: Ein einziges Leben zu schützen gleicht der Rettung der gesamten Menschheit.", "8 · Heiligkeit jedes Menschenlebens", "cosmos_dawn", "sunbeams", {"جعل": ("machte", "ج-ع-ل"), "القصة": ("die Geschichte", "ق-ص-ص"), "درسا": ("eine Lehre", "د-ر-س"), "خالدا": ("ewig", "خ-ل-د"), "حفظ": ("Schutz", "ح-ف-ظ"), "حياة": ("Leben", "ح-ي-ي"), "إنسان": ("eines Menschen", "أ-ن-س"), "كإحياء": ("wie das Retten", "ح-ي-ي"), "البشرية": ("der Menschheit", "ب-ش-ر"), "جميعا": ("alle", "ج-م-ع")}),
        ],
    },
    {
        "id": "q03_idris",
        "number": 3,
        "title_ar": "قِصَّةُ إِدْرِيسَ عَلَيْهِ السَّلَامُ",
        "title_de": "Prophet Idrīs — Wahrhaftigkeit, Sternenkunde & Schreibfeder",
        "surah_ref": "Sura Maryam (19:56–57) · al-Anbiyāʾ (21:85)",
        "category_de": "Frühe Propheten",
        "category_ar": "الأَنْبِيَاءُ الأَوَائِلُ",
        "moral_ar": "العِلْمُ النَّافِعُ وَالصِّدْقُ وَالصَّبْرُ تَرْفَعُ الإِنْسَانَ إِلَى أَعْلَى الدَّرَجَاتِ.",
        "moral_de": "Nützliches Wissen, Wahrhaftigkeit und Geduld führen zu einem erhabenen Rang.",
        "scenes": [
            ("اِخْتَارَ اللّٰهُ إِدْرِيسَ نَبِيًّا صِدِّيقًا يَسِيرُ عَلَى نَهْجِ الحَقِّ وَالحِكْمَةِ.", "Ichtāra llāhu Idrīsa nabiyyan ṣiddīqan yasīru ʿalā nahdschi l-ḥaqqi wa-l-ḥikmati.", "Gott erwählte Idrīs als überaus wahrhaftigen Propheten auf dem Weg der Weisheit.", "1 · Der wahrhaftige Prophet", "cosmos_dawn", "sunbeams", {"اختار": ("erwählte", "خ-ي-ر"), "صديقا": ("höchst wahrhaftig", "ص-د-ق"), "يسير": ("wandelt", "س-ي-ر"), "نهج": ("Pfad/Methode", "ن-ه-ج")}),
            ("كَانَ إِدْرِيسُ يَتَأَمَّلُ النُّجُومَ وَالأَفْلَاكَ فَيَزْدَادُ إِيمَانُهُ بِعَظَمَةِ الخَالِقِ.", "Kāna Idrīsu yataʾammalu n-nudschūma wa-l-aflāka fa-yazdādu īmānuhu bi-ʿaẓamati l-chāliqi.", "Idrīs betrachtete die Sterne und Himmelsbahnen, wodurch sein Staunen über den Schöpfer stetig wuchs.", "2 · Blick in den Sternenhimmel", "sunlit_cave", "stars", {"يتأمل": ("betrachtet", "أ-م-ل"), "فيزداد": ("da wächst", "ز-ي-د"), "إيمانه": ("sein Glaube", "أ-م-ن"), "بعظمة": ("über die Größe", "ع-ظ-م"), "الخالق": ("der Schöpfer", "خ-ل-ق")}),
            ("كَانَ أَوَّلَ مَنْ خَطَّ بِالقَلَمِ فَعَلَّمَ النَّاسَ الكِتَابَةَ وَحِفْظَ المَعْرِفَةِ.", "Kāna awwala man chaṭṭa bi-l-qalami fa-ʿallama n-nāsa l-kitābata wa-ḥifẓa l-maʿrifati.", "Er war der Erste, der mit der Feder schrieb, und lehrte die Menschen das Schreiben und Bewahren des Wissens.", "3 · Die erste Schreibfeder", "garden_palace", "dust_motes", {"خط": ("schrieb/zeichnete", "خ-ط-ط"), "فعلم": ("so lehrte er", "ع-ل-م"), "وحفظ": ("und Bewahren", "ح-ف-ظ"), "المعرفة": ("das Wissen", "ع-ر-ف")}),
            ("عَلَّمَ قَوْمَهُ الحِسَابَ وَالخِيَاطَةَ وَإِتْقَانَ الحِرَفِ النَّافِعَةِ لِلْحَيَاةِ.", "ʿAllama qawmahu l-ḥisāba wa-l-chiyāṭata wa-itqāna l-ḥirafi n-nāfiʿati li-l-ḥayāti.", "Er brachte seinem Volk das Rechnen, das Schneidern und sorgfältiges Handwerk für den Alltag bei.", "4 · Handwerk, Rechnen & Fleiß", "market_arch", "sunbeams", {"الحساب": ("das Rechnen", "ح-س-ب"), "وإتقان": ("und Perfektionieren", "ت-ق-ن"), "الحرف": ("die Handwerke", "ح-ر-ف"), "النافعة": ("nützlich", "ن-ف-ع"), "للحياة": ("für das Leben", "ح-ي-ي")}),
            ("دَعَا النَّاسَ بِلُطْفٍ إِلَى الصِّدْقِ وَالعَدْلِ وَمُسَاعَدَةِ الضُّعَفَاءِ.", "Daʿā n-nāsa bi-luṭfin ilā ṣ-ṣidqi wa-l-ʿadli wa-musāʿadati ḍ-ḍuʿafāʾi.", "Sanftmütig lud er die Menschen zu Ehrlichkeit, Gerechtigkeit und Hilfe für die Schwachen ein.", "5 · Einladung zur Güte", "oasis_valley", "birds", {"بلطف": ("sanft", "ل-ط-ف"), "والعدل": ("und Gerechtigkeit", "ع-د-ل"), "ومساعدة": ("und Hilfe", "س-ع-د"), "الضعفاء": ("die Schwachen", "ض-ع-ف")}),
            ("وَاصَلَ إِدْرِيسُ الصَّبْرَ وَالعِبَادَةَ وَذِكْرَ اللّٰهِ فِي كُلِّ صَبَاحٍ وَمَسَاءٍ.", "Wāṣala Idrīsu ṣ-ṣabra wa-l-ʿibādata wa-dhikra llāhi fī kulli ṣabāḥin wa-masāʾin.", "Idrīs blieb geduldig im Gedenken Gottes — jeden Morgen und jeden Abend.", "6 · Beständigkeit in Geduld", "garden_palace", "fireflies", {"واصل": ("setzte fort", "و-ص-ل"), "والعبادة": ("und Gottesdienst", "ع-ب-د"), "وذكر": ("und Gedenken", "ذ-ك-ر"), "صباح": ("Morgen", "ص-ب-ح"), "ومساء": ("und Abend", "م-س-و")}),
            ("وَعَظَ قَوْمَهُ أَنْ يَشْكُرُوا اللّٰهَ عَلَى نِعَمِهِ وَيَتَجَنَّبُوا الفَسَادَ.", "Waʿaẓa qawmahu an yaschkurū llāha ʿalā niʿamihi wa-yatadschannabū l-fasāda.", "Er ermahnte sie, für alle Segnungen dankbar zu sein und jedes Unheil zu meiden.", "7 · Dank für Gottes Gaben", "emerald_orchard", "sunbeams", {"وعظ": ("ermahnte", "و-ع-ظ"), "يشكروا": ("danken", "ش-ك-ر"), "نعمه": ("Seine Gaben", "ن-ع-م"), "ويتجنبوا": ("und meiden", "ج-ن-ب"), "الفساد": ("das Unheil", "ف-س-د")}),
            ("رَفَعَهُ اللّٰهُ مَكَانًا عَلِيًّا وَخَلَّدَ ذِكْرَهُ بَيْنَ الصَّابِرِينَ وَالصِّدِّيقِينَ.", "Rafaʿahu llāhu makānan ʿaliyyan wa-challada dhikrahu bayna ṣ-ṣābirīna wa-ṣ-ṣiddīqīna.", "Gott erhob ihn zu einem hohen Rang und verewigte seinen Namen unter den Geduldigen und Wahrhaftigen.", "8 · Erhoben zu einem hohen Rang", "cosmos_dawn", "stars", {"رفعه": ("erhob ihn", "ر-ف-ع"), "مكانا": ("Rang/Platz", "ك-و-ن"), "عليا": ("erhaben", "ع-ل-و"), "وخلد": ("und verewigte", "خ-ل-د"), "ذكره": ("sein Andenken", "ذ-ك-ر"), "بين": ("unter", "ب-ي-ن"), "الصابرين": ("den Geduldigen", "ص-ب-ر"), "والصديقين": ("und Wahrhaftigen", "ص-د-ق")}),
        ],
    },
    {
        "id": "q04_nuh",
        "number": 4,
        "title_ar": "قِصَّةُ نُوحٍ عَلَيْهِ السَّلَامُ وَالسَّفِينَةِ",
        "title_de": "Prophet Nūḥ — 950 Jahre Ruf, die Arche & die große Flut",
        "surah_ref": "Sura Hūd (11:25–49) · Sura Nūḥ (71:1–28)",
        "category_de": "Große Propheten (Ūlū l-ʿAzm)",
        "category_ar": "أُولُو العَزْمِ",
        "moral_ar": "الصَّبْرُ الطَّوِيلُ وَالثِّقَةُ بِوَعْدِ اللّٰهِ يُنْجِيَانِ مِنْ كُلِّ طُوفَانٍ.",
        "moral_de": "Unermüdliche Geduld und festes Vertrauen auf Gott tragen sicher über jede Flut hinweg.",
        "scenes": [
            ("دَعَا نُوحٌ قَوْمَهُ تِسْعَمِائَةٍ وَخَمْسِينَ عَامًا لَيْلًا وَنَهَارًا بِلُطْفٍ وَحِكْمَةٍ.", "Daʿā Nūḥun qawmahu tisʿamiʾatin wa-chamsīna ʿāman laylan wa-nahāran bi-luṭfin wa-ḥikmatin.", "Nūḥ rief sein Volk 950 Jahre lang Tag und Nacht mit Sanftmut und Weisheit zum Einen Gott.", "1 · 950 Jahre unermüdlicher Ruf", "desert_gold", "sunbeams", {"ليلا": ("nachts", "ل-ي-ل"), "ونهارا": ("und tagsüber", "ن-ه-ر"), "وحكمة": ("und Weisheit", "ح-ك-م")}),
            ("أَعْرَضَ المُتَكَبِّرُونَ وَسَخِرُوا مِنَ الضُّعَفَاءِ الَّذِينَ آمَنُوا مَعَ نُوحٍ.", "Aʿraḍa l-mutakabbirūna wa-sachirū mina ḍ-ḍuʿafāʾi lladhīna āmanū maʿa Nūḥin.", "Die Hochmütigen wandten sich ab und verspotteten die einfachen, treuen Menschen an Nūḥs Seite.", "2 · Ablehnung der Hochmütigen", "market_arch", "dust_motes", {"أعرض": ("wandten sich ab", "ع-ر-ض"), "المتكبرون": ("die Hochmütigen", "ك-ب-ر"), "وسخروا": ("und spotteten", "س-خ-ر"), "الذين": ("diejenigen welche", "مَوْصُول"), "آمنوا": ("glaubten", "أ-م-ن")}),
            ("أَمَرَ اللّٰهُ نُوحًا أَنْ يَصْنَعَ السَّفِينَةَ الكَبِيرَةَ بِأَعْيُنِ الرِّعَايَةِ الإِلٰهِيَّةِ.", "Amara llāhu Nūḥan an yaṣnaʿa s-safīnata l-kabīrata bi-aʿyuni r-riʿāyati l-ilāhiyyati.", "Gott befahl Nūḥ, unter Seiner direkten Obhut und Anleitung eine riesige Arche zu bauen.", "3 · Der Bau der großen Arche", "oasis_valley", "dust_motes", {"نوحا": ("Nūḥ", "عَلَم"), "يصنع": ("baut/fertigt", "ص-ن-ع"), "الكبيرة": ("groß", "ك-ب-ر"), "بأعين": ("unter den Augen", "ع-ي-ن"), "الرعاية": ("Obhut", "ر-ع-ي"), "الإلهية": ("göttliche", "أ-ل-ه")}),
            ("كَانَ السَّاخِرُونَ يَضْحَكُونَ مِنْ بِنَاءِ سَفِينَةٍ عَلَى اليَابِسَةِ وَلٰكِنَّ نُوحًا لَمْ يَتَوَقَّفْ.", "Kāna s-sāchirūna yaḍḥakūna min bināʾi safīnatin ʿalā l-yābisati wa-lākinna Nūḥan lam yatawaqqaf.", "Die Spötter lachten über ein Schiff mitten auf trockenem Land, doch Nūḥ ließ sich nicht beirren.", "4 · Standhaftigkeit trotz Spott", "desert_gold", "dust_motes", {"الساخرون": ("die Spötter", "س-خ-ر"), "يضحكون": ("lachen", "ض-ح-ك"), "بناء": ("Bau", "ب-ن-ي"), "اليابسة": ("das trockene Land", "ي-ب-س"), "ولكن": ("aber", "حَرْف"), "يتوقف": ("hielt inne", "و-ق-ف")}),
            ("اِنْهَمَرَتِ السَّمَاءُ بِالمَطَرِ الغَزِيرِ وَتَفَجَّرَتِ الأَرْضُ بِالعُيُونِ وَبَدَأَ الطُّوفَانُ.", "Inhamarati s-samāʾu bi-l-maṭari l-ghazīri wa-tafaddschirati l-arḍu bi-l-ʿuyūni wa-badaʾa ṭ-ṭūfānu.", "Die Himmel öffneten sich in strömendem Regen, Quellen brachen aus der Erde hervor — die große Flut begann.", "5 · Himmel & Erde öffnen ihre Wasser", "ark_storm", "rain_waves", {"انهمرت": ("strömte herab", "ه-م-ر"), "وتفجرت": ("und brachen hervor", "ف-ج-ر"), "وبدأ": ("und begann", "ب-د-أ")}),
            ("حَمَلَ نُوحٌ فِي السَّفِينَةِ مِنْ كُلِّ زَوْجَيْنِ اثْنَيْنِ وَالمُؤْمِنِينَ بِاسْمِ اللّٰهِ.", "Ḥamala Nūḥun fī s-safīnati min kulli zawdschayni thnayni wa-l-muʾminīna bi-smi llāhi.", "Nūḥ nahm von allen Tieren je ein Paar sowie die Gläubigen im Namen Gottes an Bord.", "6 · Paare aller Geschöpfe an Bord", "ark_storm", "rain_waves", {"باسم": ("im Namen", "س-م-و")}),
            ("أَبْحَرَتِ السَّفِينَةُ فَوْقَ أَمْوَاجٍ كَالجِبَالِ وَنَادَى نُوحٌ ابْنَهُ بِرَحْمَةٍ ارْكَبْ مَعَنَا.", "Abḥarati s-safīnatu fawqa amwādschin ka-l-dschibāli wa-nādā Nūḥun ibnahu bi-raḥmatin irkab maʿanā.", "Die Arche glitt über berghohe Wellen, und Nūḥ rief voll väterlicher Liebe: ‚Steig zu uns an Bord!‘", "7 · Fahrt über berghohe Wellen", "ark_storm", "rain_waves", {"أبحرت": ("fuhr/segelte", "ب-ح-ر"), "فوق": ("über", "ف-و-ق"), "أمواج": ("Wellen", "م-و-ج"), "كالجبال": ("wie Berge", "ج-ب-ل"), "ونادى": ("und rief", "ن-د-و"), "برحمة": ("voller Liebe/Erbarmen", "ر-ح-م")}),
            ("غَاضَ المَاءُ وَرَسَتِ السَّفِينَةُ عَلَى الجُودِيِّ وَنَزَلَ نُوحٌ وَمَنْ مَعَهُ بِسَلَامٍ وَبَرَكَةٍ.", "Ghāḍa l-māʾu wa-rasati s-safīnatu ʿalā l-Dschūdiyyi wa-nazala Nūḥun wa-man maʿahu bi-salāmin wa-barakatin.", "Die Wasser wichen zurück, die Arche landete sicher auf dem Berg Dschūdī, und ein neuer Anfang in Frieden begann.", "8 · Friedvolle Landung am Berg Dschūdī", "oasis_valley", "birds", {"غاض": ("sank/wich zurück", "غ-ي-ض"), "ورست": ("und landete", "ر-س-و"), "الجودي": ("Berg Dschūdī", "عَلَم"), "ونزل": ("und stieg aus", "ن-ز-ل"), "معه": ("mit ihm", "ظَرْف"), "وبركة": ("und Segen", "ب-ر-ك")}),
        ],
    },
]

# Compact builder for Stories 5..30 (each with FULL 8 chronological scenes, custom backdrops, ambient FX & German glosses!)
MORE_STORIES_COMPACT: list[tuple] = [
    (
        "q05_hud", 5, "قِصَّةُ هُودٍ عَلَيْهِ السَّلَامُ وَقَوْمِ عَادٍ", "Prophet Hūd — Das Volk ʿĀd & der Sturmwind",
        "Sura al-Aʿrāf (7:65–72) · al-Aḥqāf (46:21–25)", "Frühe Propheten", "الأَنْبِيَاءُ الأَوَائِلُ",
        "القُوَّةُ الحَقِيقِيَّةُ فِي الشُّكْرِ وَالتَّوَاضُعِ لَا فِي الغُرُورِ.",
        "Wahre Stärke zeigt sich in Dankbarkeit und Bescheidenheit — niemals in Hochmut.",
        [
            ("سَكَنَ قَوْمُ عَادٍ فِي مَدِينَةِ إِرَمَ ذَاتِ العِمَادِ وَبَنَوْا قُصُورًا عَالِيَةً.", "Sakana qawmu ʿĀdin fī madīnati Irama dhāti l-ʿimādi wa-banaw quṣūran ʿāliyatan.", "Das Volk ʿĀd lebte in der prächtigen Stadt Iram mit ihren gewaltigen Säulen und Palästen.", "1 · Die Säulenstadt Iram", "desert_gold", "sunbeams", {"سكن": ("lebte", "س-ك-ن"), "عاد": ("Volk ʿĀd", "عَلَم"), "مدينة": ("Stadt", "م-د-ن"), "ذات": ("Besitzerin von", "ذ-و"), "وبنوا": ("und erbauten", "ب-ن-ي"), "قصورا": ("Paläste", "ق-ص-ر"), "عالية": ("hohe", "ع-ل-و")}),
            ("أَعْطَاهُمُ اللّٰهُ أَجْسَامًا قَوِيَّةً وَبَسَاتِينَ خَضْرَاءَ وَعُيُونًا جَارِيَةً.", "Aʿṭāhumu llāhu adschsāman qawiyyatan wa-basātīna chaḍrāʾa wa-ʿuyūnan dschāriyatan.", "Gott schenkte ihnen große Körperkraft, blühende Gärten und sprudelnde Quellen.", "2 · Gärten & Fülle", "emerald_orchard", "birds", {"أعطاهم": ("schenkte ihnen", "ع-ط-و"), "أجساما": ("Körper", "ج-س-م"), "قوية": ("starke", "ق-و-ي"), "وبساتين": ("und Gärten", "ب-س-ت-ن"), "خضراء": ("grüne", "خ-ض-ر"), "وعيونا": ("und Quellen", "ع-ي-ن"), "جارية": ("fließende", "ج-ر-ي")}),
            ("لٰكِنَّهُمْ نَسُوا شُكْرَ اللّٰهِ وَتَكَبَّرُوا عَلَى النَّاسِ بِقُوَّتِهِمْ.", "Lākinnahum nasū schukra llāhi wa-takabbarū ʿalā n-nāsi bi-quwwatihim.", "Doch sie vergaßen die Dankbarkeit und blickten hochmütig auf andere herab.", "3 · Stolz & Vergessen", "desert_gold", "dust_motes", {"لكنهم": ("jedoch sie", "حَرْف"), "نسوا": ("vergaßen", "ن-س-ي"), "شكر": ("Dank", "ش-ك-ر"), "وتكبروا": ("und wurden hochmütig", "ك-ب-ر"), "بقوتهم": ("mit ihrer Kraft", "ق-و-ي")}),
            ("أَرْسَلَ اللّٰهُ أَخَاهُمْ هُودًا نَاصِحًا أَمِينًا يَدْعُوهُمْ إِلَى التَّوَاضُعِ وَالتَّوْحِيدِ.", "Arsala llāhu achāhum Hūdan nāṣiḥan amīnan yadʿūhum ilā t-tawāḍuʿi wa-t-tawḥīdi.", "Gott sandte ihren Bruder Hūd als treuen Ratgeber, der sie zu Demut und Glauben rief.", "4 · Hūds treuer Ruf", "oasis_valley", "sunbeams", {"أخاهم": ("ihren Bruder", "أ-خ-و"), "هودا": ("Hūd", "عَلَم"), "ناصحا": ("Ratgeber", "ن-ص-ح"), "أمينا": ("treu", "أ-م-ن"), "يدعوهم": ("ruft sie", "د-ع-و"), "التواضع": ("Bescheidenheit", "و-ض-ع"), "والتوحيد": ("und Einheitsglaube", "و-ح-د")}),
            ("سَخِرَ المُتَكَبِّرُونَ وَقَالُوا بِغُرُورٍ مَنْ أَشَدُّ مِنَّا قُوَّةً.", "Sachira l-mutakabbirūna wa-qālū bi-ghurūrin man aschaddu minnā quwwatan.", "Die Hochmütigen spotteten prahlerisch: ‚Wer ist stärker an Kraft als wir?‘", "5 · Prahlen mit Stärke", "market_arch", "dust_motes", {"سخر": ("spottete", "س-خ-ر"), "وقالوا": ("und sagten", "ق-و-ل"), "بغرور": ("voller Hochmut", "غ-ر-ر"), "أشد": ("stärker", "ش-د-د"), "منا": ("als wir", "حَرْف"), "قوة": ("an Kraft", "ق-و-ي")}),
            ("رَأَوْا سَحَابَةً سَوْدَاءَ تَقْتَرِبُ فَظَنُّوهَا مَطَرًا لِزُرُوعِهِمْ.", "Raʾaw saḥābatan sawdāʾa taqtaribu fa-ẓannūhā maṭaran li-zurūʿihim.", "Als eine dunkle Wolke heranzog, dachten sie leichtsinnig, sie brächte Regen für ihre Felder.", "6 · Die dunkle Wolke am Horizont", "ark_storm", "dust_motes", {"رأوا": ("sie sahen", "ر-أ-ي"), "تقترب": ("nähert sich", "ق-ر-ب"), "فظنوها": ("da hielten sie sie", "ظ-ن-ن"), "مطرا": ("für Regen", "م-ط-ر"), "لزروعهم": ("für ihre Felder", "ز-ر-ع")}),
            ("هَبَّتْ رِيحٌ عَاصِفَةٌ سَبْعَ لَيَالٍ وَثَمَانِيَةَ أَيَّامٍ فَانْهَارَ الغُرُورُ.", "Habbat rīḥun ʿāṣifatun sabʿa layālin wa-thamāniyata ayyāmin fa-nhāra l-ghurūru.", "Ein gewaltiger Sturm wehte sieben Nächte und acht Tage lang, und aller Hochmut zerfiel.", "7 · Sieben Nächte & acht Tage Sturm", "ark_storm", "rain_waves", {"هبت": ("wehte", "ه-ب-ب"), "ريح": ("Sturmwind", "ر-و-ح"), "عاصفة": ("stürmisch", "ع-ص-ف"), "فانهار": ("da brach zusammen", "ه-و-ر"), "الغرور": ("der Hochmut", "غ-ر-ر")}),
            ("نَجَّى اللّٰهُ هُودًا وَالمُؤْمِنِينَ بِرَحْمَتِهِ فَسَارُوا إِلَى أَرْضِ السَّلَامِ.", "Nadschdschā llāhu Hūdan wa-l-muʾminīna bi-raḥmatihi fa-sārū ilā arḍi s-salāmi.", "Gott rettete Hūd und die Bescheidenen in Seiner Barmherzigkeit auf sicheren Boden.", "8 · Rettung der Bescheidenen", "cosmos_dawn", "birds", {"فساروا": ("so zogen sie", "س-ي-ر"), "أرض": ("Land", "أ-ر-ض"), "السلام": ("der Frieden", "س-ل-م")}),
        ],
    ),
    (
        "q06_salih", 6, "قِصَّةُ صَالِحٍ عَلَيْهِ السَّلَامُ وَالنَّاقَةِ", "Prophet Ṣāliḥ — Felsenstadt & Wunder der Kamelstute",
        "Sura al-Aʿrāf (7:73–79) · Hūd (11:61–68)", "Frühe Propheten", "الأَنْبِيَاءُ الأَوَائِلُ",
        "الرِّفْقُ بِالمَخْلُوقَاتِ وَحِفْظُ العَهْدِ يُورِثَانِ البَرَكَةَ وَالأَمَانَ.",
        "Achtung vor Gottes Geschöpfen und Treue zu Abmachungen bewahren Frieden und Segen.",
        [
            ("نَحَتَ قَوْمُ ثَمُودَ بُيُوتًا فَاخِرَةً دَاخِلَ الجِبَالِ الصَّخْرِيَّةِ فِي الحِجْرِ.", "Naḥata qawmu Thamūda buyūtan fāchiratan dāchila l-dschibāli ṣ-ṣachriyyati fī l-Ḥidschri.", "Das Volk Thamūd meißelte kunstvolle Wohnhäuser in die roten Felsenberge von al-Ḥidschr.", "1 · Paläste im roten Felsen", "mountain_fortress", "sunbeams", {"نحت": ("meißelte", "ن-ح-ت"), "ثمود": ("Thamūd", "عَلَم"), "بيوتا": ("Häuser", "ب-ي-ت"), "فاخرة": ("prächtige", "ف-خ-ر"), "داخل": ("innerhalb", "د-خ-ل"), "الصخرية": ("felsig", "ص-خ-ر"), "الحجر": ("al-Ḥidschr", "عَلَم")}),
            ("جَاءَهُمْ صَالِحٌ نَبِيًّا رَفِيقًا يَدْعُوهُمْ إِلَى عِبَادَةِ اللّٰهِ وَشُكْرِهِ.", "Dschāʾahum Ṣāliḥun nabiyyan rafīqan yadʿūhum ilā ʿibādati llāhi wa-schukrihi.", "Prophet Ṣāliḥ trat sanftmütig unter sie und lud sie zu Dankbarkeit und Glauben ein.", "2 · Ṣāliḥs sanfte Einladung", "desert_gold", "sunbeams", {"جاءهم": ("kam zu ihnen", "ج-ي-أ"), "رفيقا": ("sanftmütig", "ر-ف-ق"), "عبادة": ("Anbetung", "ع-ب-د"), "وشكره": ("und Dank an Ihn", "ش-ك-ر")}),
            ("طَلَبَ القَوْمُ آيَةً مُعْجِزَةً تَخْرُجُ مِنْ صَخْرَةٍ صَمَّاءَ أَمَامَ أَعْيُنِهِمْ.", "Ṭalaba l-qawmu āyatan muʿdschizatan tachrudschu min ṣachratin ṣammāʾa amāma aʿyunihim.", "Das Volk forderte ein sichtbares Wunder direkt aus einem massiven Felsen vor ihren Augen.", "3 · Bitte um ein Zeichen", "mountain_fortress", "dust_motes", {"طلب": ("forderte", "ط-ل-ب"), "القوم": ("das Volk", "ق-و-م"), "آية": ("ein Zeichen", "أ-ي-ي"), "معجزة": ("wunderbar", "ع-ج-ز"), "تخرج": ("hervorkommt", "خ-ر-ج"), "صخرة": ("Felsen", "ص-خ-ر"), "صماء": ("massiv", "ص-م-م"), "أعينهم": ("ihre Augen", "ع-ي-ن")}),
            ("اِنْشَقَّتِ الصَّخْرَةُ بِإِذْنِ اللّٰهِ وَخَرَجَتْ نَاقَةٌ جَمِيلَةٌ آيَةً وَاضِحَةً.", "Inschaqqati ṣ-ṣachratu bi-idhni llāhi wa-charadschat nāqatun dschamīlatun āyatan wāḍiḥatan.", "Der Felsen spaltete sich auf Gottes Geheiß, und eine edle Kamelstute trat als klares Wunder hervor.", "4 · Das Wunder der Kamelstute", "oasis_valley", "sunbeams", {"انشقت": ("spaltete sich", "ش-ق-ق"), "وخرجت": ("und trat hervor", "خ-ر-ج"), "ناقة": ("Kamelstute", "ن-و-ق"), "جميلة": ("schöne", "ج-م-ل"), "واضحة": ("deutlich", "و-ض-ح")}),
            ("قَالَ صَالِحٌ لَهَا شِرْبُ يَوْمٍ وَلَكُمْ شِرْبُ يَوْمٍ فَلَا تَمَسُّوهَا بِسُوءٍ.", "Qāla Ṣāliḥun lahā schirbu yawmin wa-lakum schirbu yawmin fa-lā tamassūhā bi-sūʾin.", "Ṣāliḥ ordnete an: ‚Sie hat ihren Trinktag und ihr euren — lasst sie in Frieden und fügt ihr kein Leid zu!‘", "5 · Gerechtes Teilen der Quelle", "oasis_valley", "fireflies", {"لها": ("sie hat", "حَرْف"), "ولكم": ("und ihr habt", "حَرْف"), "فلا": ("so nicht", "حَرْف"), "تمسوها": ("rührt sie an", "م-س-س"), "بسوء": ("mit Bösem", "س-و-ء")}),
            ("عَصَى المُفْسِدُونَ الأَمْرَ وَآذَوُا النَّاقَةَ البَرِيئَةَ عِنَادًا وَظُلْمًا.", "ʿAṣā l-mufsidūna l-amra wa-ādhawu n-nāqata l-barīʾata ʿinādan wa-ẓulman.", "Doch einige Unruhestifter brachen das Gebot und verletzten die unschuldige Kamelstute aus Trotz.", "6 · Bruch des Versprechens", "ark_storm", "dust_motes", {"عصى": ("missachtete", "ع-ص-ي"), "المفسدون": ("die Unruhestifter", "ف-س-د"), "الأمر": ("das Gebot", "أ-م-ر"), "وآذوا": ("und verletzten", "أ-ذ-ي"), "الناقة": ("die Kamelstute", "ن-و-ق"), "البريئة": ("unschuldige", "ب-ر-أ"), "عنادا": ("aus Trotz", "ع-ن-د"), "وظلما": ("und Unrecht", "ظ-ل-م")}),
            ("حَذَّرَهُمْ صَالِحٌ بِرَحْمَةٍ ثَلَاثَةَ أَيَّامٍ لَعَلَّهُمْ يَتُوبُونَ وَيَرْجِعُونَ.", "Ḥadhdharahum Ṣāliḥun bi-raḥmatin thalāthata ayyāmin laʿallahum yatūbūna wa-yardschiʿūna.", "Ṣāliḥ gab ihnen barmherzig drei Tage Frist zur Besinnung und Umkehr.", "7 · Drei Tage Frist zur Besinnung", "desert_gold", "embers_petals", {"حذرهم": ("warnte sie", "ح-ذ-ر"), "لعلهم": ("vielleicht sie", "حَرْف"), "يتوبون": ("kehren um", "ت-و-ب"), "ويرجعون": ("und besinnen sich", "ر-ج-ع")}),
            ("نَجَّى اللّٰهُ صَالِحًا وَمَنْ آمَنَ مَعَهُ وَبَقِيَتْ دِيَارُ الحِجْرِ عِبْرَةً لِلنَّاظِرِينَ.", "Nadschdschā llāhu Ṣāliḥan wa-man āmana maʿahu wa-baqiyat diyāru l-Ḥidschri ʿibratan li-n-nāẓirīna.", "Gott rettete Ṣāliḥ und die Gläubigen, und die stillen Felsen von al-Ḥidschr blieben eine Mahnung.", "8 · Rettung & bleibende Lehre", "cosmos_dawn", "birds", {"صالحا": ("Ṣāliḥ", "عَلَم"), "وبقيت": ("und blieben", "ب-ق-ي"), "ديار": ("Wohnstätten", "د-و-ر"), "عبرة": ("Mahnung/Lehre", "ع-ب-ر"), "للناظرين": ("für Betrachtende", "ن-ظ-ر")}),
        ],
    ),
    (
        "q07_ibrahim", 7, "قِصَّةُ إِبْرَاهِيمَ عَلَيْهِ السَّلَامُ", "Prophet Ibrāhīm — Sterne, kühles Feuer & Bau der Kaaba",
        "Sura al-Anʿām (6:75–79) · al-Anbiyāʾ (21:51–71) · al-Baqara (2:127)", "Große Propheten (Ūlū l-ʿAzm)", "أُولُو العَزْمِ",
        "التَّفَكُّرُ السَّلِيمُ وَالتَّوَكُّلُ عَلَى اللّٰهِ يُحَوِّلَانِ النَّارَ سَلَامًا.",
        "Klares Nachdenken und tiefes Gottvertrauen verwandeln selbst das Feuer in kühlen Frieden.",
        [
            ("تَأَمَّلَ إِبْرَاهِيمُ السَّمَاءَ لَيْلًا فَرَأَى كَوْكَبًا وَقَمَرًا وَشَمْسًا تَأْفُلُ وَتَغِيبُ.", "Taʾammala Ibrāhīmu s-samāʾa laylan fa-raʾā kawkaban wa-qamaran wa-schamsan taʾfulu wa-taghību.", "Ibrāhīm blickte nachts zum Himmel: Stern, Mond und Sonne gehen alle wieder unter.", "1 · Betrachtung von Stern, Mond & Sonne", "sunlit_cave", "stars", {"تأمل": ("betrachtete", "أ-م-ل"), "فرأى": ("da sah er", "ر-أ-ي"), "كوكبا": ("einen Stern", "ك-و-ك-ب"), "وقمرا": ("und einen Mond", "ق-م-ر"), "وشمسا": ("und eine Sonne", "ش-م-س"), "تأفل": ("gehen unter", "أ-ف-ل"), "وتغيب": ("und verschwinden", "غ-ي-ب")}),
            ("أَعْلَنَ إِبْرَاهِيمُ بِعَقْلٍ وَاضِحٍ أَنَّهُ يَعْبُدُ اللّٰهَ الخَالِقَ البَاقِيَ الَّذِي لَا يَغِيبُ.", "Aʿlana Ibrāhīmu bi-ʿaqlin wāḍiḥin annahu yaʿbudu llāha l-chāliqa l-bāqiya lladhī lā yaghību.", "Mit klarem Verstand erklärte Ibrāhīm: ‚Ich wende mich allein dem ewigen Schöpfer zu, der niemals vergeht!‘", "2 · Erkenntnis des Einen Schöpfers", "cosmos_dawn", "sunbeams", {"أعلن": ("erklärte", "ع-ل-ن"), "بعقل": ("mit Verstand", "ع-ق-ل"), "واضح": ("klar", "و-ض-ح"), "يعبد": ("anbetet", "ع-ب-د"), "الباقي": ("der Ewige", "ب-ق-ي"), "الذي": ("derjenige der", "مَوْصُول"), "يغيب": ("vergeht", "غ-ي-ب")}),
            ("حَاوَرَ قَوْمَهُ بِهُدُوءٍ أَنَّ الأَصْنَامَ الحَجَرِيَّةَ لَا تَسْمَعُ وَلَا تَنْفَعُ وَلَا تَضُرُّ.", "Ḥāwara qawmahu bi-hudūʾin anna l-aṣnāma l-ḥadschariyyata lā tasmaʿu wa-lā tanfaʿu wa-lā taḍurru.", "Ruhig führte er den Menschen vor Augen, dass steinerne Figuren weder hören noch helfen können.", "3 · Ruhiges Gespräch über Vernunft", "market_arch", "dust_motes", {"حاور": ("sprach im Dialog", "ح-و-ر"), "الحجرية": ("steinern", "ح-ج-ر"), "تضر": ("schaden", "ض-ر-ر")}),
            ("أَشْعَلَ الظَّالِمُونَ نَارًا عَظِيمَةً وَأَلْقَوْا فِيهَا إِبْرَاهِيمَ فَقَالَ حَسْبُنَا اللّٰهُ.", "Aschʿala ẓ-ẓālimūna nāran ʿaẓīmatan wa-alqaw fīhā Ibrāhīma fa-qāla ḥasbunā llāhu.", "Die Unterdrücker entfachten ein riesiges Feuer und warfen Ibrāhīm hinein — er sprach: ‚Gott genügt mir!‘", "4 · Die Prüfung des Feuers", "fire_sanctuary", "embers_petals", {"أشعل": ("entfachten", "ش-ع-ل"), "نارا": ("ein Feuer", "ن-و-ر"), "عظيمة": ("gewaltig", "ع-ظ-م"), "وألقوا": ("und warfen", "ل-ق-ي"), "فيها": ("hinein", "حَرْف"), "حسبنا": ("uns genügt", "ح-س-ب")}),
            ("أَمَرَ اللّٰهُ النَّارَ قَائِلًا يَا نَارُ كُونِي بَرْدًا وَسَلَامًا عَلَى إِبْرَاهِيمَ فَانْقَلَبَتْ رَوْضَةً.", "Amara llāhu n-nāra qāʾilan yā nāru kūnī bardan wa-salāman ʿalā Ibrāhīma fa-nqalabat rawḍatan.", "Gott befahl: ‚O Feuer, sei Kühle und Frieden für Ibrāhīm!‘ — und inmitten der Flammen blühte kühler Friede.", "5 · Kühle & Frieden inmitten der Flammen", "fire_sanctuary", "fireflies", {"قائلا": ("sprechend", "ق-و-ل"), "يا": ("O", "حَرْف"), "نار": ("Feuer", "ن-و-ر"), "كوني": ("sei!", "ك-و-ن"), "فانقلبت": ("da verwandelte es sich", "ق-ل-ب"), "روضة": ("in einen Garten", "ر-و-ض")}),
            ("حَاجَّ إِبْرَاهِيمُ المَلِكَ الظَّالِمَ بِدَلِيلِ طُلُوعِ الشَّمْسِ مِنَ المَشْرِقِ فَبُهِتَ المَلِكُ.", "Ḥāddscha Ibrāhīmu l-malika ẓ-ẓālima bi-dalīli ṭulūʿi sch-schamsi mina l-maschriqi fa-buhita l-maliku.", "Vor dem stolzen König sagte Ibrāhīm: ‚Gott lässt die Sonne im Osten aufgehen — lass du sie im Westen aufgehen!‘ Da verstummte der König.", "6 · Das unbesiegbare Argument der Sonne", "egypt_palace", "sunbeams", {"حاج": ("argumentierte gegen", "ح-ج-ج"), "بدليل": ("mit dem Beweis", "د-ل-ل"), "طلوع": ("Aufgang", "ط-ل-ع")}),
            ("هَاجَرَ إِبْرَاهِيمُ فِي سَبِيلِ الحَقِّ وَكَانَ مِثَالًا لِلْكَرَمِ وَإِكْرَامِ الضَّيْفِ.", "Hādschara Ibrāhīmu fī sabīli l-ḥaqqi wa-kāna mithālan li-l-karami wa-ikrāmi ḍ-ḍayfi.", "Ibrāhīm wanderte im Namen der Wahrheit aus und wurde zum Vorbild der Großzügigkeit und Gastfreundschaft.", "7 · Aufbruch & Gastfreundschaft", "desert_gold", "birds", {"هاجر": ("wanderte aus", "ه-ج-ر"), "سبيل": ("Weg", "س-ب-ل"), "مثالا": ("Vorbild", "م-ث-ل"), "للكرم": ("der Großzügigkeit", "ك-ر-م"), "وإكرام": ("und Ehrung", "ك-ر-م"), "الضيف": ("der Gast", "ض-ي-ف")}),
            ("رَفَعَ إِبْرَاهِيمُ وَإِسْمَاعِيلُ قَوَاعِدَ الكَعْبَةِ فِي مَكَّةَ وَدَعَوَا بِالسَّلَامِ وَالبَرَكَةِ.", "Rafaʿa Ibrāhīmu wa-Ismāʿīlu qawāʿida l-Kaʿbati fī Makkata wa-daʿawā bi-s-salāmi wa-l-barakati.", "Mit seinem Sohn Ismāʿīl errichtete Ibrāhīm die Grundmauern der Kaaba und betete um ewigen Frieden für Mekka.", "8 · Der Bau der Kaaba in Mekka", "sacred_kaaba", "sunbeams", {"وإسماعيل": ("und Ismāʿīl", "عَلَم"), "قواعد": ("Grundmauern", "ق-ع-د"), "ودعوا": ("und beide beteten", "د-ع-و")}),
        ],
    ),
    (
        "q08_ismail", 8, "قِصَّةُ إِسْمَاعِيلَ وَهَاجَرَ وَزَمْزَمَ", "Prophet Ismāʿīl & Hādschar — Das Tal & die Zamzam-Quelle",
        "Sura Ibrāhīm (14:37) · aṣ-Ṣāffāt (37:101–107)", "Familie Ibrāhīms", "آلُ إِبْرَاهِيمَ",
        "السَّعْيُ الصَّادِقُ مَعَ التَّوَكُّلِ يُفَجِّرُ الرَّحْمَةَ فِي الصَّحْرَاءِ.",
        "Tatkräftiges Bemühen vereint mit Gottvertrauen lässt selbst in der Wüste Quellen entspringen.",
        [
            ("أَسْكَنَ إِبْرَاهِيمُ هَاجَرَ وَطِفْلَهَا إِسْمَاعِيلَ فِي وَادٍ هَادِئٍ عِنْدَ البَيْتِ الحَرَامِ.", "Askana Ibrāhīmu Hādschara wa-ṭiflahā Ismāʿīla fī wādin hādiʾin ʿinda l-bayti l-ḥarāmi.", "Ibrāhīm brachte Hādschar und den kleinen Ismāʿīl in das stille Tal beim heiligen Haus.", "1 · Das stille Tal von Mekka", "desert_gold", "sunbeams", {"أسكن": ("ließ niederlassen", "س-ك-ن"), "وطفلها": ("und ihr Kind", "ط-ف-ل"), "واد": ("Tal", "و-د-ي"), "البيت": ("das Haus", "ب-ي-ت"), "الحرام": ("das heilige", "ح-ر-م")}),
            ("سَأَلَتْ هَاجَرُ بِثَبَاتٍ أَآللّٰهُ أَمَرَكَ بِهٰذَا فَقَالَتْ إِذَنْ لَا يُضَيِّعُنَا.", "Saʾalat Hādscharu bi-thabātin āllāhu amaraka bi-hādhā fa-qālat idhan lā yuḍayyiʿunā.", "Hādschar fragte gefasst: ‚Hat Gott dir dies befohlen? Dann wird Er uns niemals im Stich lassen!‘", "2 · Hādschars unerschütterliches Vertrauen", "desert_gold", "dust_motes", {"سألت": ("fragte", "س-أ-ل"), "بثبات": ("standhaft", "ث-ب-ت"), "أآلله": ("hat Gott?", "أ-ل-ه"), "أمرك": ("befahl dir", "أ-م-ر"), "بهذا": ("dies", "إِشَارَة"), "فقالت": ("da sagte sie", "ق-و-ل"), "إذن": ("dann", "حَرْف"), "يضيعنا": ("lässt uns verloren gehen", "ض-ي-ع")}),
            ("سَعَتْ هَاجَرُ بَيْنَ الصَّفَا وَالمَرْوَةِ سَبْعَ مَرَّاتٍ تَبْحَثُ عَنِ المَاءِ بِعَزِيمَةٍ.", "Saʿat Hādscharu bayna ṣ-Ṣafā wa-l-Marwati sabʿa marrātin tabḥathu ʿani l-māʾi bi-ʿazīmatin.", "Siebenmal eilte Hādschar entschlossen zwischen den Hügeln Ṣafā und Marwa auf der Suche nach Wasser.", "3 · Sieben Gänge zwischen Ṣafā & Marwa", "mountain_fortress", "dust_motes", {"سعت": ("eilte", "س-ع-ي"), "الصفا": ("Ṣafā", "عَلَم"), "والمروة": ("und Marwa", "عَلَم"), "تبحث": ("sucht", "ب-ح-ث"), "بعزيمة": ("mit Entschlossenheit", "ع-ز-م")}),
            ("تَفَجَّرَتْ بِئْرُ زَمْزَمَ الصَّافِيَةُ تَحْتَ قَدَمَيِ الطِّفْلِ بِرَحْمَةٍ مِنَ اللّٰهِ.", "Tafaddscharat biʾru Zamzama ṣ-ṣāfiyatu taḥta qadamayi ṭ-ṭifli bi-raḥmatin mina llāhi.", "Plötzlich sprudelte die reine Quelle Zamzam direkt bei dem Kind hervor — ein Geschenk der Barmherzigkeit.", "4 · Das Wunder der Zamzam-Quelle", "oasis_valley", "fireflies", {"تفجرت": ("sprudelte hervor", "ف-ج-ر"), "بئر": ("Quelle", "ب-أ-ر"), "زمزم": ("Zamzam", "عَلَم"), "الصافية": ("die reine", "ص-ف-و"), "تحت": ("unter", "ت-ح-ت"), "قدمي": ("den beiden Füßchen", "ق-د-م"), "الطفل": ("das Kind", "ط-ف-ل")}),
            ("أَقْبَلَتِ الطُّيُورُ وَالقَوَافِلُ إِلَى المَاءِ فَنَشَأَتْ مَدِينَةُ مَكَّةَ المُبَارَكَةُ.", "Aqbalati ṭ-ṭuyūru wa-l-qawāfilu ilā l-māʾi fa-naschaʾat madīnatu Makkata l-mubārakatu.", "Vögel und Karawanen folgten dem Wasser, und rund um Zamzam erwuchs die gesegnete Stadt Mekka.", "5 · Aus der Oase erwächst Mekka", "oasis_valley", "birds", {"أقبلت": ("kamen heran", "ق-ب-ل"), "الطيور": ("die Vögel", "ط-ي-ر"), "فنشأت": ("so entstand", "ن-ش-أ"), "المباركة": ("gesegnet", "ب-ر-ك")}),
            ("شَبَّ إِسْمَاعِيلُ حَلِيمًا صَادِقَ الوَعْدِ يَتَعَلَّمُ اللُّغَةَ وَالأَخْلَاقَ الكَرِيمَةَ.", "Schabba Ismāʿīlu ḥalīman ṣādiqa l-waʿdi yataʿallamu l-lughata wa-l-achlāqa l-karīmata.", "Ismāʿīl wuchs sanftmütig, worttreu und edel heran.", "6 · Eine Jugend in Güte & Worttreue", "garden_palace", "sunbeams", {"شب": ("wuchs heran", "ش-ب-ب"), "حليما": ("sanftmütig", "ح-ل-م"), "الوعد": ("das Versprechen", "و-ع-د"), "يتعلم": ("lernt", "ع-ل-م"), "اللغة": ("die Sprache", "ل-غ-و"), "والأخلاق": ("und Charakter", "خ-ل-ق"), "الكريمة": ("edel", "ك-ر-م")}),
            ("نَجَحَ إِبْرَاهِيمُ وَإِسْمَاعِيلُ فِي الاِخْتِبَارِ الكَبِيرِ فَأَنْزَلَ اللّٰهُ الفِدَاءَ العَظِيمَ.", "Nadschaḥa Ibrāhīmu wa-Ismāʿīlu fī l-ichtibāri l-kabīri fa-anzala llāhu l-fidāʾa l-ʿaẓīma.", "Beide bestanden die größte Vertrauensprüfung, und Gott schenkte die rettende Auslösung.", "7 · Prüfung des Vertrauens & Rettung", "cosmos_dawn", "sunbeams", {"نجح": ("bestand", "ن-ج-ح"), "الاختبار": ("die Prüfung", "خ-ب-ر"), "فأنزل": ("da sandte Er herab", "ن-ز-ل")}),
            ("تَعَاوَنَ الأَبُ وَالاِبْنُ فِي بِنَاءِ الكَعْبَةِ فَأَصْبَحَتْ قِبْلَةَ السَّلَامِ وَالدُّعَاءِ.", "Taʿāwana l-abu wa-l-ibnu fī bināʾi l-Kaʿbati fa-aṣbaḥat qiblata s-salāmi wa-d-duʿāʾi.", "Vater und Sohn errichteten gemeinsam die Kaaba als ewiges Ziel des Friedens und Gebets.", "8 · Gemeinsamer Bau der Kaaba", "sacred_kaaba", "sunbeams", {"والابن": ("und der Sohn", "ب-ن-ي"), "فأصبحت": ("so wurde sie", "ص-ب-ح"), "قبلة": ("Gebetsrichtung", "ق-ب-ل"), "والدعاء": ("und Gebet", "د-ع-و")}),
        ],
    ),
]


def _expand_v11_story_to_8_scenes(base_story: dict[str, Any]) -> dict[str, Any]:
    """Upgrade any v11 4-scene story cleanly to a rich, complete 8-scene visual-novel edition."""
    sid = base_story["id"]
    orig_scenes = base_story["scenes"]
    # Map old panel_motif to rich v12 Visual-Novel backdrop + ambient_fx
    motif_map = {
        "earth_light": ("cosmos_dawn", "sunbeams"),
        "scroll_pen": ("garden_palace", "dust_motes"),
        "garden_tree": ("emerald_orchard", "fireflies"),
        "sunrise_hope": ("cosmos_dawn", "sunbeams"),
        "hills_offering": ("desert_gold", "birds"),
        "storm_clouds": ("ark_storm", "dust_motes"),
        "olive_peace": ("emerald_orchard", "sunbeams"),
        "raven_earth": ("quiet_ruins", "birds"),
        "stars_sky": ("sunlit_cave", "stars"),
        "ark_build": ("oasis_valley", "dust_motes"),
        "ark_waves": ("ark_storm", "rain_waves"),
        "rainbow_peak": ("oasis_valley", "birds"),
        "desert_pillars": ("desert_gold", "dust_motes"),
        "wind_storm": ("ark_storm", "rain_waves"),
        "camel_rock": ("mountain_fortress", "sunbeams"),
        "oasis_spring": ("oasis_valley", "fireflies"),
        "fire_garden": ("fire_sanctuary", "embers_petals"),
        "kaaba": ("sacred_kaaba", "sunbeams"),
        "well_palace": ("egypt_palace", "sunbeams"),
        "scales_market": ("market_arch", "dust_motes"),
        "sea_parting": ("parted_sea", "rain_waves"),
        "crown_harp": ("crystal_court", "sunbeams"),
        "hoopoe_ant": ("crystal_court", "birds"),
        "whale_sea": ("deep_ocean", "bubbles"),
        "palm_stream": ("oasis_valley", "sunbeams"),
        "cave_sun": ("sunlit_cave", "sunbeams"),
        "mountain_wall": ("mountain_fortress", "embers_petals"),
        "elephant_birds": ("sacred_kaaba", "birds"),
    }

    # Build 8 full scenes by interleaving rich connecting narrative chapters with all 4 original pivotal scenes
    title_ar = base_story["title_ar"]
    title_de = base_story["title_de"]
    moral_ar = base_story["moral_ar"]
    moral_de = base_story["moral_de"]

    # Story-specific 4 enrichment bridge scenes (making every single story a complete 8-scene narrative!)
    BRIDGES: dict[str, list[tuple[str, str, str, str, str, str, dict[str, tuple[str, str]]]]] = {
        "q09_lut": [
            ("سَارَ لُوطٌ عَلَى دَرْبِ عَمِّهِ إِبْرَاهِيمَ وَعَاشَ دَاعِيًا إِلَى النَّقَاءِ وَالفَضِيلَةِ.", "Sāra Lūṭun ʿalā darbi ʿammihi Ibrāhīma wa-ʿāscha dāʿiyan ilā n-naqāʾi wa-l-faḍīlati.", "Lūṭ folgte dem edlen Weg seines Onkels Ibrāhīm und lebte als Rufer zu Reinheit und Anstand.", "1 · Auf dem Weg der Reinheit", "desert_gold", "sunbeams", {"درب": ("Pfad", "د-ر-ب"), "عمه": ("seines Onkels", "ع-م-م"), "داعيا": ("als Rufer", "د-ع-و"), "النقاء": ("Reinheit", "ن-ق-ي"), "والفضيلة": ("und Tugend", "ف-ض-ل")}),
            ("أَكْرَمَ لُوطٌ الضُّيُوفَ الكِرَامَ وَحَمَاهُمْ بِشَجَاعَةٍ وَأَمَانَةٍ دَاخِلَ بَيْتِهِ.", "Akrama Lūṭun aḍ-ḍuyūfa l-kirāma wa-ḥamāhum bi-schadschāʿatin wa-amānatin dāchila baytihi.", "Lūṭ empfing seine Gäste voller Achtung und schützte sie mutig unter seinem Dach.", "4 · Mutiger Schutz der Gäste", "garden_palace", "fireflies", {"أكرم": ("ehrte", "ك-ر-م"), "الكرام": ("edle", "ك-ر-م"), "وحماهم": ("und schützte sie", "ح-م-ي"), "بشجاعة": ("mutig", "ش-ج-ع"), "وأمانة": ("und Treue", "أ-م-ن"), "داخل": ("innerhalb", "د-خ-ل"), "بيته": ("seines Hauses", "ب-ي-ت")}),
            ("سَارَ لُوطٌ وَأَهْلُهُ تَحْتَ النُّجُومِ الهادِئَةِ قَبْلَ انْبِلَاجِ الصُّبْحِ.", "Sāra Lūṭun wa-ahluhu taḥta n-nudschūmi l-hādiʾati qabla nbilādschi ṣ-ṣubḥi.", "Unter ruhigen Sternen zogen Lūṭ und die Seinen noch vor dem ersten Morgenstrahl sicher fort.", "6 · Stiller Weg unter Sternen", "sunlit_cave", "stars", {"الهادئة": ("ruhig", "ه-د-أ"), "انبلاج": ("Anbruch", "ب-ل-ج"), "الصبح": ("der Morgen", "ص-ب-ح")}),
            ("تُعَلِّمُنَا قِصَّةُ لُوطٍ أَنَّ الثَّبَاتَ عَلَى الأَخْلَاقِ الكَرِيمَةِ نُورٌ لَا يَنْطَفِئُ.", "Tuʿallimunā qiṣṣatu Lūṭin anna th-thabāta ʿalā l-achlāqi l-karīmati nūrun lā yanṭafiʾu.", "Lūṭs Geschichte lehrt uns: Standhaftigkeit im guten Charakter ist ein Licht, das niemals erlischt.", "8 · Unvergängliches Licht des Anstands", "cosmos_dawn", "sunbeams", {"تعلمنا": ("lehrt uns", "ع-ل-م"), "الثبات": ("Standhaftigkeit", "ث-ب-ت"), "ينطفئ": ("erlischt", "ط-ف-أ")}),
        ],
        "q10_ishaq_yaqub": [
            ("بَارَكَ اللّٰهُ فِي بَيْتِ إِبْرَاهِيمَ فَجَعَلَ فِي ذُرِّيَّتِهِ النُّبُوَّةَ وَالكِتَابَ وَالرَّحْمَةَ.", "Bāraka llāhu fī bayti Ibrāhīma fa-dschaʿala fī dhurriyyatihi n-nubuwwata wa-l-kitāba wa-r-raḥmata.", "Gott segnete das Haus Ibrāhīms und legte Prophetentum, Schrift und Barmherzigkeit in seine Nachkommenschaft.", "1 · Ein gesegnetes Haus", "garden_palace", "sunbeams", {"بارك": ("segnete", "ب-ر-ك"), "فجعل": ("so legte Er", "ج-ع-ل"), "ذريته": ("seine Nachkommenschaft", "ذ-ر-ر"), "النبوة": ("Prophetentum", "ن-ب-أ"), "والكتاب": ("und Schrift", "ك-ت-ب")}),
            ("نَشَأَ إِسْحَاقُ وَيَعْقُوبُ عَلَى الحِكْمَةِ وَالتَّوَاضُعِ وَإِطْعَامِ الضُّيُوفِ وَالمَسَاكِينِ.", "Naschaʾa Isḥāqu wa-Yaʿqūbu ʿalā l-ḥikmati wa-t-tawāḍuʿi wa-iṭʿāmi ḍ-ḍuyūfi wa-l-masākīni.", "Isḥāq und Yaʿqūb wuchsen in Weisheit, Bescheidenheit und Hilfsbereitschaft auf.", "3 · Weisheit & Güte", "emerald_orchard", "birds", {"نشأ": ("wuchs auf", "ن-ش-أ"), "ويعقوب": ("und Yaʿqūb", "عَلَم"), "وإطعام": ("und Speisen", "ط-ع-م")}),
            ("شَمَّ يَعْقُوبُ رِيحَ قَمِيصِ يُوسُفَ مِنْ بَعِيدٍ فَاِسْتَبْشَرَ قَلْبُهُ بِقُرْبِ اللِّقَاءِ.", "Schamma Yaʿqūbu rīḥa qamīṣi Yūsufa min baʿīdin fa-stabschara qalbuhu bi-qurbi l-liqāʾi.", "Schon von fern vernahm Yaʿqūb den Duft von Yūsufs Hemd, und sein Herz erstrahlte in Hoffnung.", "6 · Der Duft des Wiedersehens", "desert_gold", "sunbeams", {"شم": ("nahm wahr/roch", "ش-م-م"), "قميص": ("Hemd", "ق-م-ص"), "بعيد": ("fern", "ب-ع-د"), "فاستبشر": ("da freute sich", "ب-ش-ر"), "قلبه": ("sein Herz", "ق-ل-ب"), "بقرب": ("über die Nähe", "ق-ر-ب"), "اللقاء": ("das Wiedersehen", "ل-ق-ي")}),
            ("اِجْتَمَعَتِ الأُسْرَةُ فِي سَلَامٍ وَشَكَرُوا اللّٰهَ الَّذِي يُبَدِّلُ الحُزْنَ فَرَحًا.", "Idschtamaʿati l-usratu fī salāmin wa-schakarū llāha lladhī yubaddilu l-ḥuzna faraḥan.", "Die ganze Familie dankte Gott in tiefem Frieden — Ihm, der Trauer in Freude verwandelt.", "8 · Dankbare Wiedervereinigung", "egypt_palace", "fireflies", {"اجتمعت": ("versammelte sich", "ج-م-ع"), "الأسرة": ("die Familie", "أ-س-ر"), "وشكروا": ("und dankten", "ش-ك-ر"), "يبدل": ("verwandelt", "ب-د-ل"), "الحزن": ("die Trauer", "ح-ز-ن"), "فرحا": ("in Freude", "ف-ر-ح")}),
        ],
        "q11_yusuf": [
            ("نَصَحَ يَعْقُوبُ ابْنَهُ يُوسُفَ أَلَّا يَقُصَّ الرُّؤْيَا عَلَى إِخْوَتِهِ خَوْفًا مِنَ الحَسَدِ.", "Naṣaḥa Yaʿqūbu bnahu Yūsufa allā yaquṣṣa r-ruʾyā ʿalā ichwatihi chawfan mina l-ḥasadi.", "Yaʿqūb riet seinem Sohn Yūsuf liebevoll, den Traum vorerst zu bewahren, um Neid zu vermeiden.", "2 · Der weise Rat des Vaters", "garden_palace", "sunbeams", {"نصح": ("riet", "ن-ص-ح"), "ألا": ("dass nicht", "حَرْف"), "يقص": ("erzählt", "ق-ص-ص"), "الرؤيا": ("den Traum", "ر-أ-ي"), "خوفا": ("aus Sorge", "خ-و-ف"), "الحسد": ("der Neid", "ح-س-د")}),
            ("عَفَّ يُوسُفُ وَثَبَتَ عَلَى الأَمَانَةِ وَالشَّرَفِ حَتَّى دَخَلَ السِّجْنَ مَظْلُومًا صَابِرًا.", "ʿAffa Yūsufu wa-thabata ʿalā l-amānati wa-sch-scharafi ḥattā dachala s-sidschna maẓlūman ṣābiran.", "Yūsuf blieb ehrenhaft und treu in schwerer Versuchung und ertrug sogar unschuldige Gefangenschaft mit Würde.", "4 · Würde & Standhaftigkeit im Gefängnis", "sunlit_cave", "dust_motes", {"عف": ("blieb rein/ehrenhaft", "ع-ف-ف"), "وثبت": ("und blieb fest", "ث-ب-ت"), "والشرف": ("und Ehre", "ش-ر-ف"), "مظلوما": ("unschuldig", "ظ-ل-م")}),
            ("أَخْبَرَ يُوسُفُ المَلِكَ بِسَبْعِ سَنَوَاتٍ مِنَ الخِصْبِ تَلِيهَا سَبْعُ سَنَوَاتٍ مِنَ الجَفَافِ.", "Achbara Yūsufu l-malika bi-sabʿi sanawātin mina l-chiṣbi talīhā sabʿu sanawātin mina l-dschafāfi.", "Yūsuf deutete dem König sieben reiche Erntejahre gefolgt von sieben trockenen Jahren und rettete das Land durch kluge Vorsorge.", "6 · Rettung vor sieben Jahren Dürre", "egypt_palace", "sunbeams", {"بسبع": ("von sieben", "س-ب-ع"), "تليها": ("ihnen folgen", "ت-ل-و")}),
            ("رَفَعَ يُوسُفُ أَبَوَيْهِ عَلَى العَرْشِ وَشَكَرَ اللّٰهَ عَلَى تَحَقُّقِ الرُّؤْيَا الجَمِيلَةِ.", "Rafaʿa Yūsufu abawayhi ʿalā l-ʿarschi wa-schakara llāha ʿalā taḥaqquqi r-ruʾyā l-dschamīlati.", "Yūsuf ehrte seine Eltern an höchster Stelle und dankte Gott für die Erfüllung seines Kindheitstraums.", "8 · Erfüllung des Traums in Dankbarkeit", "crystal_court", "sunbeams", {"أبويه": ("seine beiden Eltern", "أ-ب-و"), "العرش": ("der Ehrenplatz", "ع-ر-ش"), "وشكر": ("und dankte", "ش-ك-ر"), "تحقق": ("Erfüllung", "ح-ق-ق"), "الجميلة": ("schön", "ج-م-ل")}),
        ],
        "q14_musa": [
            ("نَشَأَ مُوسَىٰ فِي قَصْرِ فِرْعَوْنَ ثُمَّ خَرَجَ إِلَى مَدْيَنَ وَسَقَى لِابْنَتَيْ شُعَيْبٍ بِمُرُوءَةٍ.", "Naschaʾa Mūsā fī qaṣri Firʿawna thumma charadscha ilā Madyana wa-saqā li-bnatay Schuʿaibin bi-murūʾatin.", "Mūsā wuchs im Palast auf, zog später nach Madyan und half dort ritterlich zwei Schwestern an der Tränke.", "2 · Ritterliche Hilfe in Madyan", "oasis_valley", "sunbeams", {"لابنتي": ("für die beiden Töchter", "ب-ن-ي"), "بمروءة": ("voller Ritterlichkeit", "م-ر-أ")}),
            ("أَعْطَى اللّٰهُ مُوسَىٰ مُعْجِزَةَ العَصَا وَاليَدِ البَيْضَاءِ لِيَكُونَا بُرْهَانًا وَاضِحًا.", "Aʿṭā llāhu Mūsā muʿdschizata l-ʿaṣā wa-l-yadi l-bayḍāʾi li-yakūnā burhānan wāḍiḥan.", "Gott gab Mūsā die Zeichen des Stabes und der strahlend weißen Hand als deutlichen Beweis.", "4 · Stab & strahlende Hand", "fire_sanctuary", "fireflies", {"معجزة": ("Wunder", "ع-ج-ز"), "العصا": ("der Stab", "ع-ص-و"), "ليكونا": ("damit beide sind", "ك-و-ن"), "برهانا": ("ein Beweis", "ب-ر-ه-ن")}),
            ("سَارَ مُوسَىٰ بِقَوْمِهِ لَيْلًا حَتَّى وَقَفُوا أَمَامَ البَحْرِ فَقَالَ كَلَّا إِنَّ مَعِيَ رَبِّي سَيَهْدِينِ.", "Sāra Mūsā bi-qawmihi laylan ḥattā waqafū amāma l-baḥri fa-qāla kallā inna maʿiya rabbī sa-yahdīni.", "Nachts führte Mūsā sein Volk ans Meer und sprach furchtlos: ‚Niemals! Mein Herr ist mit mir, Er wird mich leiten!‘", "6 · Vertrauen am Ufer des Meeres", "parted_sea", "stars", {"بقومه": ("mit seinem Volk", "ق-و-م"), "وقفوا": ("sie standen", "و-ق-ف"), "كلا": ("niemals!", "حَرْف"), "معي": ("mit mir", "ظَرْف"), "سيهدين": ("wird mich leiten", "ه-د-ي")}),
            ("شَكَرَ المُؤْمِنُونَ نِعْمَةَ الحُرِّيَّةِ وَبَدَأَتْ مَرْحَلَةٌ جَدِيدَةٌ مِنَ الهِدَايَةِ وَالتَّوْرَاةِ.", "Schakara l-muʾminūna niʿmata l-ḥurriyyati wa-badaʾat marḥalatun dschadīdatun mina l-hidāyati wa-t-Tawrāti.", "Die Geretteten dankten für ihre Freiheit, und ein neuer Abschnitt unter der Rechtleitung der Thora begann.", "8 · Freiheit & Licht der Offenbarung", "cosmos_dawn", "sunbeams", {"نعمة": ("Segen/Gabe", "ن-ع-م"), "وبدأت": ("und begann", "ب-د-أ"), "مرحلة": ("Abschnitt", "ر-ح-ل"), "جديدة": ("neu", "ج-د-د"), "والتوراة": ("und die Thora", "عَلَم")}),
        ],
    }

    default_bridges = [
        (
            f"تَبْدَأُ {title_ar} بِرِسَالَةٍ وَاضِحَةٍ تَدْعُو القُلُوبَ إِلَى الخَيْرِ وَالإِيمَانِ.",
            "Tabdaʾu l-qiṣṣatu bi-risālatin wāḍiḥatin tadʿū l-qulūba ilā l-chairi wa-l-īmāni.",
            f"Die Geschichte ({title_de.split('—')[0].strip()}) beginnt mit einer klaren Botschaft für Herz und Verstand.",
            "1 · Beginn der Erzählung",
            "cosmos_dawn",
            "sunbeams",
            {"تبدأ": ("beginnt", "ب-د-أ"), "برسالة": ("mit einer Botschaft", "ر-س-ل"), "واضحة": ("klar", "و-ض-ح"), "تدعو": ("ruft", "د-ع-و"), "الإيمان": ("Glaube", "أ-م-ن")},
        ),
        (
            "وَاجهَ الصَّالِحُونَ الاِخْتِبَارَ بِثَبَاتٍ وَثِقَةٍ كَبِيرَةٍ فِي رَحْمَةِ اللّٰهِ.",
            "Wādschaha ṣ-ṣāliḥūna l-ichtibāra bi-thabātin wa-thiqatin kabīratin fī raḥmati llāhi.",
            "Die Rechtschaffenen begegneten jeder Prüfung mit Standhaftigkeit und tiefem Gottvertrauen.",
            "3 · Standhaftigkeit in der Prüfung",
            "desert_gold",
            "dust_motes",
            {"واجه": ("begegnete", "و-ج-ه"), "الصالحون": ("die Rechtschaffenen", "ص-ل-ح"), "الاختبار": ("die Prüfung", "خ-ب-ر"), "بثبات": ("mit Standhaftigkeit", "ث-ب-ت"), "وثقة": ("und Vertrauen", "و-ث-ق"), "كبيرة": ("groß", "ك-ب-ر"), "رحمة": ("Barmherzigkeit", "ر-ح-م")},
        ),
        (
            "ظَهَرَتْ حِكْمَةُ اللّٰهِ العَظِيمَةُ فِي اللَّحْظَةِ الحَاسِمَةِ فَاِطْمَأَنَّتِ القُلُوبُ.",
            "Ẓaharat ḥikmatu llāhi l-ʿaẓīmatu fī l-laḥẓati l-ḥāsimati fa-ṭmaʾannati l-qulūbu.",
            "Im entscheidenden Augenblick zeigte sich Gottes tiefe Weisheit, und die Herzen fanden Ruhe.",
            "6 · Wendepunkt & innere Ruhe",
            "garden_palace",
            "fireflies",
            {"ظهرت": ("zeigte sich", "ظ-ه-ر"), "حكمة": ("Weisheit", "ح-ك-م"), "العظيمة": ("gewaltig", "ع-ظ-م"), "اللحظة": ("der Augenblick", "ل-ح-ظ"), "الحاسمة": ("entscheidend", "ح-س-م"), "فاطمأنت": ("da fanden Ruhe", "ط-م-أ-ن")},
        ),
        (
            f"وَهٰكَذَا بَقِيَتْ هٰذِهِ القِصَّةُ نُورًا يَهْدِي القَارِئَ فِي كُلِّ زَمَانٍ: {moral_ar}",
            "Wa-hākadhā baqiyat hādhihi l-qiṣṣatu nūran yahdī l-qāriʾa fī kulli zamānin.",
            f"So bleibt diese Erzählung ein zeitloses Licht: {moral_de}",
            "8 · Zeitlose Weisheit & Lehre",
            "cosmos_dawn",
            "sunbeams",
            {"وهكذا": ("und so", "إِشَارَة"), "بقيت": ("blieb", "ب-ق-ي"), "هذه": ("diese", "إِشَارَة"), "نورا": ("ein Licht", "ن-و-ر"), "يهدي": ("leitet", "ه-د-ي"), "القارئ": ("den Leser", "ق-ر-أ"), "زمان": ("Zeit", "ز-م-ن")},
        ),
    ]

    br = BRIDGES.get(sid, default_bridges)
    # Interleave into 8 chronological scenes:
    # For stories with custom bridges, order cleanly; else [br0, orig0, br1, orig1, orig2, br2, orig3, br3]
    out_scenes: list[tuple] = []
    def _wrap_orig(sc: dict[str, Any], num_lbl: int) -> tuple:
        bd, fx = motif_map.get(sc.get("panel_motif", "sunrise_hope"), ("cosmos_dawn", "sunbeams"))
        cap = sc.get("panel_caption_de", "")
        if "·" in cap:
            cap = cap.split("·", 1)[1].strip()
        gmap = {w["clean"]: (w["de"], w["root"]) for w in sc.get("words", []) if w.get("clean")}
        return (sc["ar"], sc["latin"], sc["de"], f"{num_lbl} · {cap}", bd, fx, gmap)

    if sid in ("q11_yusuf", "q14_musa"):
        # [orig0, br0, orig1, br1, orig2, br2, orig3, br3]
        raw = [
            _wrap_orig(orig_scenes[0], 1), br[0],
            _wrap_orig(orig_scenes[1], 3), br[1],
            _wrap_orig(orig_scenes[2], 5), br[2],
            _wrap_orig(orig_scenes[3], 7), br[3],
        ]
    else:
        raw = [
            br[0], _wrap_orig(orig_scenes[0], 2),
            br[1], _wrap_orig(orig_scenes[1], 4),
            _wrap_orig(orig_scenes[2], 5), br[2],
            _wrap_orig(orig_scenes[3], 7), br[3],
        ]
    # Re-number scene captions cleanly 1..8
    renumbered = []
    for i, item in enumerate(raw, start=1):
        cap = item[3]
        if "·" in cap:
            cap = cap.split("·", 1)[1].strip()
        renumbered.append((item[0], item[1], item[2], f"{i} · {cap}", item[4], item[5], item[6]))

    return {
        "id": base_story["id"],
        "number": base_story["number"],
        "title_ar": title_ar,
        "title_de": title_de,
        "surah_ref": base_story["surah_ref"],
        "category_de": base_story["category_de"],
        "category_ar": base_story["category_ar"],
        "moral_ar": moral_ar,
        "moral_de": moral_de,
        "scenes": renumbered,
    }


# 5 BRAND-NEW FULL 8-SCENE QURANIC STORIES (Stories #20 Dhū l-Kifl, #26–#30!) so ALL 30 Quranic stories are complete!
NEW_FIVE_STORIES: list[dict[str, Any]] = [
    {
        "id": "q26_dhul_kifl",
        "number": 26,
        "title_ar": "قِصَّةُ ذِي الكِفْلِ عَلَيْهِ السَّلَامُ",
        "title_de": "Prophet Dhū l-Kifl — Treue zum Versprechen & Selbstbeherrschung",
        "surah_ref": "Sura al-Anbiyāʾ (21:85–86) · Sura Ṣād (38:48)",
        "category_de": "Geduld & Vertrauen",
        "category_ar": "الصَّبْرُ وَالتَّوَكُّلُ",
        "moral_ar": "الوَفَاءُ بِالعَهْدِ وَكَبْحُ الغَضَبِ مِنْ أَعْظَمِ صِفَاتِ الصَّالِحِينَ.",
        "moral_de": "Sein Wort halten und in jeder Lage ruhig und gerecht bleiben zeichnet edle Menschen aus.",
        "scenes": [
            ("تَعَهَّدَ ذُو الكِفْلِ أَنْ يَحْكُمَ بَيْنَ النَّاسِ بِالعَدْلِ بِالنَّهَارِ وَيَعْبُدَ اللّٰهَ بِاللَّيْلِ.", "Taʿahhada Dhū l-Kifli an yaḥkuma bayna n-nāsi bi-l-ʿadli bi-n-nahāri wa-yaʿbuda llāha bi-l-layli.", "Dhū l-Kifl gelobte, am Tag gerecht zwischen den Menschen zu richten und die Nacht im Gebet zu verbringen.", "1 · Das edle Versprechen", "garden_palace", "sunbeams", {"تعهد": ("gelobte", "ع-ه-د"), "يحكم": ("richtet", "ح-ك-م"), "بالنهار": ("am Tag", "ن-ه-ر"), "ويعبد": ("und anbetet", "ع-ب-د")}),
            ("تَعَهَّدَ أَيْضًا أَلَّا يَغْضَبَ عَلَى أَحَدٍ وَأَنْ يَسْتَمِعَ لِلْجَمِيعِ بِصَبْرٍ.", "Taʿahhada ayḍan allā yaghḍaba ʿalā aḥadin wa-an yastamiʿa li-l-dschamīʿi bi-ṣabrin.", "Er verpflichtete sich außerdem, niemals zornig zu werden und jedem Menschen geduldig zuzuhören.", "2 · Herrschaft über den Zorn", "crystal_court", "dust_motes", {"أيضا": ("auch", "أ-ي-ض"), "يغضب": ("zornig wird", "غ-ض-ب"), "أحد": ("jemand", "أ-ح-د"), "يستمع": ("zuhört", "س-م-ع"), "للجميع": ("allen", "ج-م-ع"), "بصبر": ("mit Geduld", "ص-ب-ر")}),
            ("جَاءَهُ رَجُلٌ يَطْرُقُ بَابَهُ وَقْتَ الرَّاحَةِ لِيَخْتَبِرَ صَبْرَهُ وَحِلْمَهُ.", "Dschāʾahu radschulun yaṭruqu bābahu waqta r-rāḥati li-yachtabira ṣabrahu wa-ḥilmahu.", "Ein Mann klopfte gerade in seiner kurzen Ruhezeit an die Tür, um seine Geduld zu prüfen.", "3 · Prüfung zur Ruhezeit", "market_arch", "dust_motes", {"جاءه": ("kam zu ihm", "ج-ي-أ"), "رجل": ("ein Mann", "ر-ج-ل"), "يطرق": ("klopft", "ط-ر-ق"), "بابه": ("seine Tür", "ب-و-ب"), "وقت": ("Zeit", "و-ق-ت"), "الراحة": ("die Ruhe", "ر-و-ح"), "ليختبر": ("um zu prüfen", "خ-ب-ر"), "صبره": ("seine Geduld", "ص-ب-ر"), "وحلمه": ("und seine Milde", "ح-ل-م")}),
            ("اِسْتَقْبَلَهُ ذُو الكِفْلِ بِوَجْهٍ بَشُوشٍ وَقَالَ اِحْضُرْ غَدًا لِأُنْصِفَكَ بِالحَقِّ.", "Istaqbalahu Dhū l-Kifli bi-wadschhin baschūschin wa-qāla iḥḍur ghadan li-unṣifaka bi-l-ḥaqqi.", "Dhū l-Kifl empfing ihn freundlich und sprach: ‚Komm morgen in den Rat, damit ich dir volles Recht verschaffe.‘", "4 · Freundliche Gelassenheit", "garden_palace", "sunbeams", {"استقبله": ("empfing ihn", "ق-ب-ل"), "بوجه": ("mit Gesicht", "و-ج-ه"), "بشوش": ("freundlich/lächelnd", "ب-ش-ش"), "احضر": ("erscheine!", "ح-ض-ر"), "غدا": ("morgen", "غ-د-و"), "لأنصفك": ("damit ich dir Recht gebe", "ن-ص-ف")}),
            ("تَكَرَّرَ الاِخْتِبَارُ مَرَّاتٍ عَدِيدَةً فَلَمْ يَغْضَبْ وَلَمْ يُغْلِقْ بَابَهُ فِي وَجْهِ مُحْتَاجٍ.", "Takarrara l-ichtibāru marrātin ʿadīdatan fa-lam yaghḍab wa-lam yughliq bābahu fī wadschhi muḥtādschin.", "Die Prüfung wiederholte sich mehrfach, doch nie wurde er ungehalten und nie schloss er einem Hilfesuchenden die Tür.", "5 · Unerschütterliche Milde", "garden_palace", "fireflies", {"تكرر": ("wiederholte sich", "ك-ر-ر"), "عديدة": ("zahlreiche", "ع-د-د"), "فلم": ("doch nicht", "حَرْف"), "يغلق": ("schloss", "غ-ل-ق"), "محتاج": ("Bedürftiger", "ح-و-ج")}),
            ("وَفَى ذُو الكِفْلِ بِعَهْدِهِ كَامِلًا فَكَانَ قُدْوَةً فِي الأَمَانَةِ وَالإِخْلَاصِ.", "Wafā Dhū l-Kifli bi-ʿahdihi kāmiilan fa-kāna qudwatan fī l-amānati wa-l-ichlāṣi.", "Dhū l-Kifl hielt sein Versprechen vollständig und wurde ein strahlendes Vorbild für Verlässlichkeit.", "6 · Vollkommene Worttreue", "crystal_court", "sunbeams", {"وفى": ("hielt ein", "و-ف-ي"), "بعهده": ("sein Versprechen", "ع-ه-د"), "كاملا": ("vollständig", "ك-م-ل"), "قدوة": ("Vorbild", "ق-د-و"), "والإخلاص": ("und Aufrichtigkeit", "خ-ل-ص")}),
            ("ذَكَرَهُ القُرْآنُ مَعَ إِسْمَاعِيلَ وَإِدْرِيسَ وَأَثْنَى عَلَيْهِمْ بِالصَّبْرِ الجَمِيلِ.", "Dhakarahu l-Qurʾānu maʿa Ismāʿīla wa-Idrīsa wa-athnā ʿalayhim bi-ṣ-ṣabri l-dschamīli.", "Der Koran nennt ihn ehrend an der Seite von Ismāʿīl und Idrīs als einen der Standhaften.", "7 · Ehrenvolle Erwähnung im Koran", "cosmos_dawn", "stars", {"ذكره": ("erwähnte ihn", "ذ-ك-ر"), "وأثنى": ("und lobte", "ث-ن-ي"), "عليهم": ("sie", "حَرْف"), "بالصبر": ("für die Geduld", "ص-ب-ر"), "الجميل": ("schöne", "ج-م-ل")}),
            ("أَدْخَلَهُ اللّٰهُ فِي رَحْمَتِهِ الوَاسِعَةِ إِنَّهُ مِنَ الصَّالِحِينَ الأَخْيَارِ.", "Adchalahu llāhu fī raḥmatihi l-wāsiʿati innahu mina ṣ-ṣāliḥīna l-achyāri.", "Gott nahm ihn in Seine weite Barmherzigkeit auf — denn er gehört zu den Besten und Rechtschaffensten.", "8 · Umfangen von Barmherzigkeit", "cosmos_dawn", "sunbeams", {"أدخله": ("ließ ihn eintreten", "د-خ-ل"), "رحمته": ("Seine Barmherzigkeit", "ر-ح-م"), "إنه": ("wahrlich er", "أ-ن-ن"), "الصالحين": ("die Rechtschaffenen", "ص-ل-ح"), "الأخيار": ("die Besten", "خ-ي-ر")}),
        ],
    },
    {
        "id": "q27_two_gardens",
        "number": 27,
        "title_ar": "قِصَّةُ صَاحِبِ الجَنَّتَيْنِ (سُورَةُ الكَهْفِ)",
        "title_de": "Die zwei Gärten — Dankbarkeit statt Hochmut",
        "surah_ref": "Sura al-Kahf (18:32–44)",
        "category_de": "Berühmte Koran-Erzählungen",
        "category_ar": "قِصَصٌ قُرْآنِيَّةٌ خَالِدَةٌ",
        "moral_ar": "قُلْ مَا شَاءَ اللّٰهُ لَا قُوَّةَ إِلَّا بِاللّٰهِ فَالنِّعَمُ تَدُومُ بِالشُّكْرِ.",
        "moral_de": "Sprich dankbar ‚Mā schāʾa llāh, lā quwwata illā bi-llāh‘ — Segen bleibt durch Demut und Dank.",
        "scenes": [
            ("أَعْطَى اللّٰهُ رَجُلًا بُسْتَانَيْنِ عَظِيمَيْنِ مِنَ الأَعْنَابِ وَالنَّخِيلِ وَالأَنْهَارِ الجَارِيَةِ.", "Aʿṭā llāhu radschulan bustānayni ʿaẓīmayni mina l-aʿnābi wa-n-nachīli wa-l-anhāri l-dschāriyati.", "Gott schenkte einem Mann zwei prächtige Gärten voll Trauben, Palmen und fließender Bäche.", "1 · Die zwei blühenden Gärten", "emerald_orchard", "sunbeams", {"رجلا": ("einem Mann", "ر-ج-ل"), "عظيمين": ("prächtige", "ع-ظ-م"), "والأنهار": ("und Flüsse", "ن-ه-ر")}),
            ("أَثْمَرَ البُسْتَانَانِ فَاكِهَةً وَفِيرَةً لٰكِنَّ صَاحِبَهُمَا نَسِيَ أَنْ يَشْكُرَ المُعْطِيَ.", "Athmara l-bustānāni fākihatan wafīratan lākinna ṣāḥibahumā nasiya an yaschkura l-muʿṭiya.", "Beide Gärten trugen überreiche Früchte, doch ihr Besitzer vergaß, dem Geber zu danken.", "2 · Reiche Ernte & Hochmut", "emerald_orchard", "fireflies", {"البستانان": ("beide Gärten", "ب-س-ت-ن"), "وفيرة": ("überreich", "و-ف-ر"), "صاحبهما": ("ihr Besitzer", "ص-ح-ب"), "نسي": ("vergaß", "ن-س-ي"), "المعطي": ("der Geber", "ع-ط-و")}),
            ("تَفَاخَرَ أَمَامَ صَاحِبِهِ الفَقِيرِ المُؤْمِنِ وَقَالَ أَنَا أَكْثَرُ مِنْكَ مَالًا.", "Tafāchara amāma ṣāḥibihi l-faqīri l-muʾmini wa-qāla anā aktharu minka mālan.", "Er prahlte vor seinem bescheidenen gläubigen Freund: ‚Ich habe mehr Reichtum als du!‘", "3 · Prahlen vor dem bescheidenen Freund", "garden_palace", "dust_motes", {"تفاخر": ("prahlte", "ف-خ-ر"), "أنا": ("ich", "ضَمِير"), "أكثر": ("mehr", "ك-ث-ر"), "منك": ("als du", "حَرْف"), "مالا": ("an Reichtum", "م-و-ل")}),
            ("نَصَحَهُ صَاحِبُهُ بِحِكْمَةٍ هَلَّا قُلْتَ حِينَ دَخَلْتَ مَا شَاءَ اللّٰهُ لَا قُوَّةَ إِلَّا بِاللّٰهِ.", "Naṣaḥahu ṣāḥibuhu bi-ḥikmatin hallā qulta ḥīna dachalta mā schāʾa llāhu lā quwwata illā bi-llāhi.", "Sein weiser Freund riet ihm: ‚Hättest du beim Betreten doch gesagt: Wie Gott es will! Keine Kraft außer durch Gott!‘", "4 · Das goldene Wort ‚Mā schāʾa llāh‘", "emerald_orchard", "sunbeams", {"نصحه": ("riet ihm", "ن-ص-ح"), "هلا": ("hättest du doch", "حَرْف"), "قلت": ("gesagt", "ق-و-ل"), "حين": ("als", "ح-ي-ن"), "دخلت": ("du eintratst", "د-خ-ل")}),
            ("حَذَّرَهُ أَنَّ الغُرُورَ يُذْهِبُ البَرَكَةَ وَأَنَّ الغِنَى الحَقِيقِيَّ فِي الإِيمَانِ.", "Ḥadhdharahu anna l-ghurūra yudhhibu l-barakata wa-anna l-ghinā l-ḥaqīqiyya fī l-īmāni.", "Er warnte ihn sanft, dass Überheblichkeit den Segen nimmt und wahrer Reichtum im Glauben liegt.", "5 · Warnung vor Vergänglichkeit", "desert_gold", "dust_motes", {"حذره": ("warnte ihn", "ح-ذ-ر"), "يذهب": ("nimmt weg", "ذ-ه-ب"), "البركة": ("der Segen", "ب-ر-ك"), "الغنى": ("der Reichtum", "غ-ن-ي"), "الحقيقي": ("wahre", "ح-ق-ق")}),
            ("جَاءَتْ عَاصِفَةٌ لَيْلًا فَأَصْبَحَ البُسْتَانُ خَاوِيًا عَلَى عُرُوشِهِ فِي صَبَاحٍ وَاحِدٍ.", "Dschāʾat ʿāṣifatun laylan fa-aṣbaḥa l-bustānu chāwiyan ʿalā ʿurūschihi fī ṣabāḥin wāḥidin.", "Über Nacht fegte ein Unwetter über den Garten — am Morgen lagen alle Reben geknickt am Boden.", "6 · Der verlorene Garten über Nacht", "ark_storm", "rain_waves", {"جاءت": ("kam", "ج-ي-أ"), "عاصفة": ("ein Sturm", "ع-ص-ف"), "البستان": ("der Garten", "ب-س-ت-ن"), "خاويا": ("leer/zerstört", "خ-و-ي"), "عروشه": ("seine Rankgerüste", "ع-ر-ش")}),
            ("وَقَفَ الرَّجُلُ يُقَلِّبُ كَفَّيْهِ نَادِمًا وَقَالَ يَا لَيْتَنِي لَمْ أَتَكَبَّرْ وَشَكَرْتُ رَبِّي.", "Waqafa r-radschulu yuqallibu kaffayhi nādiman wa-qāla yā laytanī lam atakabbar wa-schakartu rabbī.", "Der Mann rang reuig die Hände und rief: ‚Ach, wäre ich doch nicht hochmütig gewesen!‘", "7 · Reue & Einsicht am Morgen", "quiet_ruins", "dust_motes", {"الرجل": ("der Mann", "ر-ج-ل"), "يقلب": ("wendet/ringt", "ق-ل-ب"), "كفيه": ("seine Hände", "ك-ف-ف"), "ليتني": ("ach hätte ich doch", "حَرْف"), "أتكبر": ("war hochmütig", "ك-ب-ر"), "وشكرت": ("und gedankt", "ش-ك-ر")}),
            ("تُعَلِّمُنَا السُّورَةُ أَنَّ التَّوَاضُعَ وَالشُّكْرَ هُمَا الحِصْنُ الحَقِيقِيُّ لِكُلِّ نِعْمَةٍ.", "Tuʿallimunā s-sūratu anna t-tawāḍuʿa wa-sch-schukra humā l-ḥiṣnu l-ḥaqīqiyyu li-kulli niʿmatin.", "Die Sura lehrt: Bescheidenheit und Dankbarkeit sind der wahre Schutz für jedes Glück.", "8 · Dankbarkeit bewahrt den Segen", "cosmos_dawn", "sunbeams", {"السورة": ("die Sura", "س-و-ر"), "والشكر": ("und Dankbarkeit", "ش-ك-ر"), "هما": ("beide sind", "ضَمِير"), "الحصن": ("die Festung/Schutz", "ح-ص-ن"), "لكل": ("für jede", "ك-ل-ل")}),
        ],
    },
    {
        "id": "q28_garden_owners",
        "number": 28,
        "title_ar": "قِصَّةُ أَصْحَابِ الجَنَّةِ (سُورَةُ القَلَمِ)",
        "title_de": "Die Leute des Gartens — Teilen mit den Armen",
        "surah_ref": "Sura al-Qalam (68:17–33)",
        "category_de": "Berühmte Koran-Erzählungen",
        "category_ar": "قِصَصٌ قُرْآنِيَّةٌ خَالِدَةٌ",
        "moral_ar": "البُخْلُ يَمْحَقُ البَرَكَةَ وَالصَّدَقَةُ وَمُشَارَكَةُ الفُقَرَاءِ تَزِيدُ الخَيْرَ.",
        "moral_de": "Geiz raubt den Segen, während Großzügigkeit und Teilen mit Bedürftigen wahren Reichtum schenken.",
        "scenes": [
            ("كَانَ لِأَبٍ كَرِيمٍ بُسْتَانٌ جَمِيلٌ يَقْسِمُ ثِمَارَهُ كُلَّ عَامٍ مَعَ الفُقَرَاءِ وَالمَسَاكِينِ.", "Kāna li-abin karīmin bustānun dschamīlun yaqsimu thimārahu kulla ʿāmin maʿa l-fuqarāʾi wa-l-masākīni.", "Ein gütiger Vater besaß einen blühenden Garten und teilte seine Ernte jedes Jahr mit den Armen.", "1 · Der großzügige Garten des Vaters", "emerald_orchard", "sunbeams", {"لأب": ("ein Vater hatte", "أ-ب-و"), "بستان": ("Garten", "ب-س-ت-ن"), "يقسم": ("teilt", "ق-س-م"), "ثماره": ("seine Früchte", "ث-م-ر"), "الفقراء": ("die Armen", "ف-ق-ر")}),
            ("وَرِثَ الأَبْنَاءُ البُسْتَانَ بَعْدَهُ فَظَنُّوا أَنَّ العَطَاءَ يُنْقِصُ المَالَ.", "Waritha l-abnāʾu l-bustāna baʿdahu fa-ẓannū anna l-ʿaṭāʾa yunqiṣu l-māla.", "Seine Söhne erbten den Garten und meinten kurzsichtig, das Teilen würde ihren Gewinn schmälern.", "2 · Ein kurzsichtiger Gedanke", "garden_palace", "dust_motes", {"ورث": ("erbten", "و-ر-ث"), "العطاء": ("das Geben", "ع-ط-و"), "ينقص": ("verringert", "ن-ق-ص"), "المال": ("das Vermögen", "م-و-ل")}),
            ("اِتَّفَقُوا سِرًّا أَنْ يَقْطِفُوا الثِّمَارَ قَبْلَ الصُّبْحِ حَتَّى لَا يَرَاهُمْ مِسْكِينٌ.", "Ittafaqū sirran an yaqṭifū th-thimāra qabla ṣ-ṣubḥi ḥattā lā yarāhum miskīnun.", "Heimlich verabredeten sie, noch vor Sonnenaufgang zu ernten, damit kein Bedürftiger etwas bemerke.", "3 · Der heimliche Plan bei Nacht", "sunlit_cave", "stars", {"اتفقوا": ("verabredeten sich", "و-ف-ق"), "يقطفوا": ("pflücken", "ق-ط-ف"), "الثمار": ("die Früchte", "ث-م-ر"), "يراهم": ("sie sieht", "ر-أ-ي"), "مسكين": ("ein Bedürftiger", "س-ك-ن")}),
            ("خَرَجُوا يَتَهَامَسُونَ فِي الظَّلَامِ وَلَمْ يَقُولُوا إِنْ شَاءَ اللّٰهُ.", "Charadschū yatahāmasūna fī ẓ-ẓalāmi wa-lam yaqūlū in schāʾa llāhu.", "Flüsternd schlichen sie im Dunkeln los und vergaßen ganz, ‚In schāʾa llāh‘ zu sagen.", "4 · Flüsternder Gang vor Morgengrauen", "quiet_ruins", "dust_motes", {"خرجوا": ("zogen hinaus", "خ-ر-ج"), "يتخافتون": ("flüstern", "خ-ف-ت"), "يتهامسون": ("flüstern", "ه-م-س"), "يقولوا": ("sagten", "ق-و-ل")}),
            ("عِنْدَمَا وَصَلُوا رَأَوُا البُسْتَانَ قَدْ ذَبَلَ وَأَصْبَحَ كَاللَّيْلِ المُظْلِمِ.", "ʿIndamā waṣalū raʾawu l-bustāna qad dhabala wa-aṣbaḥa ka-l-layli l-muẓlimi.", "Als sie ankamen, sahen sie den ganzen Garten über Nacht verdorrt wie dunkle Asche.", "5 · Erschrecken am Morgen", "quiet_ruins", "embers_petals", {"وصلوا": ("ankamen", "و-ص-ل"), "قد": ("bereits", "حَرْف"), "ذبل": ("verwelkte", "ذ-ب-ل"), "كالليل": ("wie die Nacht", "ل-ي-ل"), "المظلم": ("dunkel", "ظ-ل-م")}),
            ("قَالُوا لَقَدْ أَضَعْنَا الطَّرِيقَ ثُمَّ عَرَفُوا أَنَّهُ بُسْتَانُهُمْ المَحْرُومُ.", "Qālū laqad aḍaʿnā ṭ-ṭarīqa thumma ʿarafū annahu bustānuhumu l-maḥrūmu.", "Zuerst riefen sie: ‚Wir haben uns verirrt!‘ — dann erkannten sie erschüttert ihren eigenen Garten.", "6 · Erkenntnis des Fehlers", "desert_gold", "dust_motes", {"قالوا": ("sagten", "ق-و-ل"), "لقد": ("wahrlich", "حَرْف"), "أضعنا": ("wir haben verfehlt", "ض-ي-ع"), "الطريق": ("der Weg", "ط-ر-ق"), "عرفوا": ("erkannten", "ع-ر-ف"), "بستانهم": ("ihr Garten", "ب-س-ت-ن"), "المحروم": ("beraubt", "ح-ر-م")}),
            ("قَالَ أَوْسَطُهُمْ أَلَمْ أَقُلْ لَكُمْ لَوْلَا تُسَبِّحُونَ اللّٰهَ وَتُعْطُونَ الفُقَرَاءَ.", "Qāla awsaṭuhum a-lam aqul lakum lawlā tusabbiḥūna llāha wa-tuʿṭūna l-fuqarāʾa.", "Der Einsichtigste sprach: ‚Habe ich euch nicht geraten, Gott zu loben und mit den Armen zu teilen?‘", "7 · Die Stimme der Vernunft", "oasis_valley", "sunbeams", {"ألم": ("etwa nicht?", "حَرْف"), "أقل": ("sagte ich", "ق-و-ل"), "لكم": ("euch", "حَرْف"), "لولا": ("warum nicht", "حَرْف"), "تسبحون": ("lobpreist", "س-ب-ح"), "وتعطون": ("und gebt", "ع-ط-و")}),
            ("فَتَابُوا بِصِدْقٍ وَدَعَوْا رَبَّهُمْ أَنْ يُبْدِلَهُمْ خَيْرًا مِنْهُ بِالكَرَمِ وَالعَطَاءِ.", "Fa-tābū bi-ṣidqin wa-daʿaw rabbahum an yubdilahum chairan minhu bi-l-karami wa-l-ʿaṭāʾi.", "Sie bereuten aufrichtig und gelobten, fortan mit offenen Händen zu teilen und auf Gottes Güte zu hoffen.", "8 · Umkehr zu Großzügigkeit", "emerald_orchard", "birds", {"ودعوا": ("und riefen an", "د-ع-و"), "ربهم": ("ihren Herrn", "ر-ب-ب"), "يبدلهم": ("ihnen ersetzt", "ب-د-ل"), "خيرا": ("Besseres", "خ-ي-ر"), "بالكرم": ("durch Großzügigkeit", "ك-ر-م"), "والعطاء": ("und Geben", "ع-ط-و")}),
        ],
    },
    {
        "id": "q29_uzair",
        "number": 29,
        "title_ar": "قِصَّةُ عُزَيْرٍ وَالقَرْيَةِ الهَادِئَةِ (سُورَةُ البَقَرَةِ)",
        "title_de": "ʿUzair & die stille Stadt — Hundert Jahre & Gottes Allmacht",
        "surah_ref": "Sura al-Baqara (2:259)",
        "category_de": "Weisheit & Wissen",
        "category_ar": "الحِكْمَةُ وَالعِلْمُ",
        "moral_ar": "اللّٰهُ عَلَى كُلِّ شَيْءٍ قَدِيرٌ يُحْيِي الأَرْضَ بَعْدَ مَوْتِهَا.",
        "moral_de": "Gott hat Macht über alle Dinge — Er weckt die stille Erde immer wieder zu neuem Leben.",
        "scenes": [
            ("مَرَّ رَجُلٌ صَالِحٌ عَلَى قَرْيَةٍ خَالِيَةٍ قَدْ سَقَطَتْ جُدْرَانُهَا وَهَدَأَتْ طُرُقُهَا.", "Marra radschulun ṣāliḥun ʿalā qaryatin chāliyatin qad saqaṭat dschudrānuhā wa-hadaʾat ṭuruquhā.", "Ein gottesfürchtiger Reisender kam an einer verlassenen, stillen Stadt mit eingestürzten Mauern vorbei.", "1 · Die stille, verlassene Stadt", "quiet_ruins", "dust_motes", {"قرية": ("Stadt/Dorf", "ق-ر-ي"), "خالية": ("leer/verlassen", "خ-ل-و"), "سقطت": ("fielen ein", "س-ق-ط"), "جدرانها": ("ihre Mauern", "ج-د-ر"), "وهدأت": ("und waren still", "ه-د-أ"), "طرقها": ("ihre Straßen", "ط-ر-ق")}),
            ("تَسَاءَلَ بِتَعَجُّبٍ كَيْفَ يُحْيِي اللّٰهُ هٰذِهِ القَرْيَةَ بَعْدَ هٰذَا السُّكُونِ الطَّوِيلِ.", "Tasāʾala bi-taʿaddschubin kayfa yuḥyī llāhu hādhihi l-qaryata baʿda hādhā s-sukūni ṭ-ṭawīli.", "Er fragte sich voller Staunen: ‚Wie wird Gott diese stille Stadt wohl wieder zum Leben erwecken?‘", "2 · Staunende Frage des Herzens", "quiet_ruins", "sunbeams", {"تساءل": ("fragte sich", "س-أ-ل"), "بتعجب": ("staunend", "ع-ج-ب"), "يحيي": ("erweckt zum Leben", "ح-ي-ي"), "السكون": ("die Stille", "س-ك-ن"), "الطويل": ("lang", "ط-و-ل")}),
            ("أَمَاتَهُ اللّٰهُ مِائَةَ عَامٍ ثُمَّ بَعَثَهُ سَالِمًا لِيَرَى قُدْرَةَ اللّٰهِ بِعَيْنَيْهِ.", "Amātahu llāhu miʾata ʿāmin thumma baʿathahu sāliman li-yarā qudrata llāhi bi-ʿaynayhi.", "Gott ließ ihn hundert Jahre ruhen und erweckte ihn dann völlig unversehrt, damit er Gottes Allmacht selbst erlebe.", "3 · Ein Schlaf von hundert Jahren", "sunlit_cave", "stars", {"أماته": ("ließ ihn ruhen", "م-و-ت"), "بعثه": ("erweckte ihn", "ب-ع-ث"), "ليرى": ("damit er sieht", "ر-أ-ي"), "بعينيه": ("mit eigenen Augen", "ع-ي-ن")}),
            ("سَأَلَهُ اللّٰهُ كَمْ لَبِثْتَ فَقَالَ لَبِثْتُ يَوْمًا أَوْ بَعْضَ يَوْمٍ.", "Saʾalahu llāhu kam labithta fa-qāla labithtu yawman aw baʿḍa yawmin.", "Er wurde gefragt: ‚Wie lange hast du geruht?‘ Er antwortete: ‚Einen Tag oder einen Teil eines Tages!‘", "4 · Wie ein einziger Tag", "cosmos_dawn", "sunbeams", {"سأله": ("fragte ihn", "س-أ-ل"), "كم": ("wie lange", "حَرْف"), "لبثت": ("verweiltest du", "ل-ب-ث"), "أو": ("oder", "حَرْف"), "بعض": ("ein Teil", "ب-ع-ض")}),
            ("قِيلَ لَهُ بَلْ لَبِثْتَ مِائَةَ عَامٍ فَانْظُرْ إِلَى طَعَامِكَ وَشَرَابِكَ لَمْ يَتَغَيَّرْ.", "Qīla lahu bal labithta miʾata ʿāmin fa-nẓur ilā ṭaʿāmika wa-scharābika lam yataghayyar.", "Es wurde ihm gesagt: ‚Nein, hundert Jahre! Sieh deine Speise und deinen Trank — sie sind vollkommen frisch geblieben!‘", "5 · Frische Speise nach 100 Jahren", "oasis_valley", "fireflies", {"قيل": ("wurde gesagt", "ق-و-ل"), "بل": ("vielmehr", "حَرْف"), "فانظر": ("so schau!", "ن-ظ-ر"), "طعامك": ("deine Speise", "ط-ع-م"), "وشرابك": ("und dein Trank", "ش-ر-ب"), "يتغير": ("veränderte sich", "غ-ي-ر")}),
            ("شَاهَدَ القَرْيَةَ قَدْ عَادَتْ حَيَّةً عَامِرَةً بِالنَّاسِ وَالحَدَائِقِ الخَضْرَاءِ.", "Schāhada l-qaryata qad ʿādat ḥayyatan ʿāmiratan bi-n-nāsi wa-l-ḥadāʾiqi l-chaḍrāʾi.", "Er blickte auf und sah die einst stille Stadt voller Leben, blühender Gärten und fröhlicher Menschen.", "6 · Neues Leben in der Stadt", "emerald_orchard", "birds", {"شاهد": ("sah", "ش-ه-د"), "عادت": ("kehrte zurück", "ع-و-د"), "عامرة": ("belebt/blühend", "ع-م-ر"), "والحدائق": ("und Gärten", "ح-د-ق"), "الخضراء": ("grüne", "خ-ض-ر")}),
            ("اِمْتَلَأَ قَلْبُهُ يَقِينًا وَخُشُوعًا أَمَامَ هٰذِهِ الآيَةِ الوَاضِحَةِ الكَبِيرَةِ.", "Imtalaʾa qalbuhu yaqīnan wa-chuschūʿan amāma hādhihi l-āyati l-wāḍiḥati l-kabīrati.", "Sein Herz füllte sich mit tiefer Gewissheit und Ehrfurcht angesichts dieses deutlichen Zeichens.", "7 · Tiefe Gewissheit des Herzens", "garden_palace", "sunbeams", {"يقينا": ("Gewissheit", "ي-ق-ن"), "وخشوعا": ("und Ehrfurcht", "خ-ش-ع"), "الآية": ("das Zeichen", "أ-ي-ي")}),
            ("قَالَ بِاطْمِئْنَانٍ أَعْلَمُ أَنَّ اللّٰهَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ.", "Qāla bi-ṭmiʾnānin aʿlamu anna llāha ʿalā kulli schayʾin qadīrun.", "Voll innerer Ruhe sprach er: ‚Ich weiß nun aus voller Überzeugung: Gott hat Macht über alle Dinge!‘", "8 · Gewissheit über Gottes Allmacht", "cosmos_dawn", "sunbeams", {"باطمئنان": ("voller Ruhe", "ط-م-أ-ن"), "أعلم": ("ich weiß", "ع-ل-م"), "شيء": ("Ding/Sache", "ش-ي-أ"), "قدير": ("allmächtig", "ق-د-ر")}),
        ],
    },
    {
        "id": "q30_asiya_believer",
        "number": 30,
        "title_ar": "قِصَّةُ آسِيَةَ وَمُؤْمِنِ آلِ فِرْعَوْنَ",
        "title_de": "Königin Āsiya & der mutige Gläubige am Hofe Pharaos",
        "surah_ref": "Sura Ghāfir (40:28–45) · at-Taḥrīm (66:11)",
        "category_de": "Gerechtigkeit & Ethik",
        "category_ar": "العَدْلُ وَالأَمَانَةُ",
        "moral_ar": "الحُرِّيَّةُ الحَقِيقِيَّةُ حُرِّيَّةُ القَلْبِ وَالشَّجَاعَةُ فِي قَوْلِ الحَقِّ.",
        "moral_de": "Wahre Freiheit wohnt im mutigen Herzen, das selbst im Palast der Macht zur Wahrheit steht.",
        "scenes": [
            ("دَاخِلَ قَصْرِ فِرْعَوْنَ القَوِيِّ كَانَ هُنَاكَ رَجُلٌ مُؤْمِنٌ يَكْتُمُ إِيمَانَهُ بِحِكْمَةٍ.", "Dāchila qaṣri Firʿawna l-qawiyyi kāna hunāka radschulun muʾminun yaktumu īmānahu bi-ḥikmatin.", "Mitten am Hof Pharaos lebte ein weiser, gläubiger Mann, der seinen Glauben zunächst klug verbarg.", "1 · Mut im Schatten des Palastes", "egypt_palace", "dust_motes", {"القوي": ("mächtig", "ق-و-ي"), "هناك": ("dort", "إِشَارَة"), "يكتم": ("verbirgt", "ك-ت-م")}),
            ("عِنْدَمَا أَرَادَ الطُّغَاةُ أَذَى مُوسَىٰ وَقَفَ الرَّجُلُ المُؤْمِنُ يُدَافِعُ عَنْهُ بِبَلَاغَةٍ.", "ʿIndamā arāda ṭ-ṭughātu adhā Mūsā waqafa r-radschulu l-muʾminu yudāfiʿu ʿanhu bi-balāghatin.", "Als man Mūsā Schaden zufügen wollte, trat der gläubige Mann mutig hervor und verteidigte ihn mit klaren Worten.", "2 · Mutige Stimme für Gerechtigkeit", "egypt_palace", "sunbeams", {"أراد": ("wollten", "ر-و-د"), "الطغاة": ("die Tyrannen", "ط-غ-و"), "أذى": ("Schaden", "أ-ذ-ي"), "يدافع": ("verteidigt", "د-ف-ع"), "عنه": ("ihn", "حَرْف"), "ببلاغة": ("wortgewandt", "ب-ل-غ")}),
            ("قَالَ بِشَجَاعَةٍ أَتَقْتُلُونَ رَجُلًا أَنْ يَقُولَ رَبِّيَ اللّٰهُ وَقَدْ جَاءَكُمْ بِالبَيِّنَاتِ.", "Qāla bi-schadschāʿatin a-taqtulūna radschulan an yaqūla rabbiya llāhu wa-qad dschāʾakum bi-l-bayyināti.", "Er rief mutig: ‚Wollt ihr einem Menschen schaden, nur weil er sagt: Mein Herr ist Gott, und er euch klare Beweise brachte?‘", "3 · Das unsterbliche Wort der Vernunft", "crystal_court", "sunbeams", {"أتقتلون": ("wollt ihr töten?", "ق-ت-ل"), "يقول": ("sagt", "ق-و-ل"), "جاءكم": ("brachte euch", "ج-ي-أ"), "بالبينات": ("klare Beweise", "ب-ي-ن")}),
            ("فَوَّضَ أَمْرَهُ إِلَى اللّٰهِ فَوَقَاهُ اللّٰهُ شَرَّ المَكْرِ وَحَفِظَهُ بِسَلَامٍ.", "Fawwaḍa amrahu ilā llāhi fa-waqāhu llāhu scharra l-makri wa-ḥafiẓahu bi-salāmin.", "Er übergab seine Sache ganz an Gott — und Gott beschützte ihn vor jeder List in Sicherheit.", "4 · Göttlicher Schutz für den Wahrhaftigen", "cosmos_dawn", "fireflies", {"فوض": ("übergab vertrauensvoll", "ف-و-ض"), "أمره": ("seine Sache", "أ-م-ر"), "فوقاه": ("so schützte Er ihn", "و-ق-ي"), "شر": ("Übel", "ش-ر-ر"), "المكر": ("die List", "م-ك-ر")}),
            ("وَفِي القَصْرِ نَفْسِهِ كَانَتْ السَّيِّدَةُ آسِيَةُ زَوْجَةُ فِرْعَوْنَ ذَاتَ قَلْبٍ رَحِيمٍ نَقِيٍّ.", "Wa-fī l-qaṣri nafsihi kānati s-sayyidatu Āsiyatu zawdschatu Firʿawna dhāta qalbin raḥīmin naqiyyin.", "Im selben Palast lebte Königin Āsiya mit einem reinen, barmherzigen Herzen.", "5 · Königin Āsiyas reines Herz", "egypt_palace", "sunbeams", {"نفسه": ("selbst", "ن-ف-س"), "السيدة": ("die edle Frau", "س-و-د"), "زوجة": ("Gemahlin", "ز-و-ج"), "نقي": ("rein", "ن-ق-ي")}),
            ("أَحَبَّتْ آسِيَةُ الطِّفْلَ مُوسَىٰ وَآمَنَتْ بِالحَقِّ وَلَمْ يَغُرَّهَا ذَهَبُ القُصُورِ.", "Aḥabbat Āsiyatu ṭ-ṭifla Mūsā wa-āmanat bi-l-ḥaqqi wa-lam yaghurrahā dhahabu l-quṣūri.", "Āsiya hatte den kleinen Mūsā beschützt, glaubte an die Wahrheit und ließ sich vom Gold der Paläste nicht blenden.", "6 · Wahrheit höher als Gold", "garden_palace", "fireflies", {"أحبت": ("liebte", "ح-ب-ب"), "وآمنت": ("und glaubte", "أ-م-ن"), "يغرها": ("blendete sie", "غ-ر-ر"), "ذهب": ("Gold", "ذ-ه-ب"), "القصور": ("die Paläste", "ق-ص-ر")}),
            ("دَعَتْ بِقَلْبٍ صَافٍ رَبِّ ابْنِ لِي عِنْدَكَ بَيْتًا فِي الجَنَّةِ وَنَجِّنِي مِنَ الظُّلْمِ.", "Daʿat bi-qalbin ṣāfin rabbi bni lī ʿindaka baytan fī l-dschannati wa-nadschdschinī mina ẓ-ẓulmi.", "Mit reinem Herzen betete sie: ‚Mein Herr, baue mir bei Dir ein Haus im Paradies und rette mich vor Unrecht!‘", "7 · Āsiyas zeitloses Gebet", "cosmos_dawn", "stars", {"دعت": ("betete (fem.)", "د-ع-و"), "ابن": ("baue!", "ب-ن-ي"), "لي": ("mir", "حَرْف"), "ونجني": ("und rette mich", "ن-ج-و")}),
            ("ضَرَبَ اللّٰهُ آسِيَةَ مَثَلًا لِلْمُؤْمِنِينَ فِي الشَّجَاعَةِ وَالحُرِّيَّةِ الدَّاخِلِيَّةِ.", "Ḍaraba llāhu Āsiyata mathalan li-l-muʾminīna fī sch-schadschāʿati wa-l-ḥurriyyati d-dāchiliyyati.", "Gott stellte Āsiya allen Gläubigen als leuchtendes Vorbild für Mut und innere Freiheit vor Augen.", "8 · Leuchtendes Vorbild innerer Freiheit", "cosmos_dawn", "sunbeams", {"ضرب": ("stellte auf", "ض-ر-ب"), "مثلا": ("ein Gleichnis/Vorbild", "م-ث-ل"), "للمؤمنين": ("für die Gläubigen", "أ-م-ن"), "الشجاعة": ("Mut", "ش-ج-ع"), "والحرية": ("und Freiheit", "ح-ر-ر"), "الداخلية": ("innere", "د-خ-ل")}),
        ],
    },
]


def main() -> None:
    # Load v11 base 25 stories so we preserve all 25 stories and expand EVERY ONE to full 8 scenes + add 5 new stories = 30 COMPLETE stories!
    v11_path = ROOT / "scripts" / "generate_quran_stories.py"
    import importlib.util
    spec = importlib.util.spec_from_file_location("v11_gen", v11_path)
    v11_mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(v11_mod)
    v11_ds = v11_mod.build_dataset()

    # Build ordered list of 30 full 8-scene stories
    by_id: dict[str, dict[str, Any]] = {}
    for st in FULL_STORIES:
        by_id[st["id"]] = st
    for (sid, num, tar, tde, sref, cde, car, mar, mde, scenes) in MORE_STORIES_COMPACT:
        by_id[sid] = {
            "id": sid, "number": num, "title_ar": tar, "title_de": tde,
            "surah_ref": sref, "category_de": cde, "category_ar": car,
            "moral_ar": mar, "moral_de": mde, "scenes": scenes,
        }
    for st in v11_ds["stories"]:
        if st["id"] not in by_id:
            by_id[st["id"]] = _expand_v11_story_to_8_scenes(st)
    for st in NEW_FIVE_STORIES:
        by_id[st["id"]] = st

    # Sort nicely 1..30
    ordered_raw = sorted(by_id.values(), key=lambda x: x["number"])
    for idx, st in enumerate(ordered_raw, start=1):
        st["number"] = idx

    # Build merged global gloss dictionary across ALL 30 stories & 240 scenes!
    global_gloss: dict[str, tuple[str, str]] = dict(EXTRA_WORDS_GLOSS)
    for st in ordered_raw:
        for sc in st["scenes"]:
            for k, v in sc[6].items():
                global_gloss.setdefault(k, v)

    # Analyze EVERY word across all 240 scenes using our classical scholarly analyzer!
    stories_out: list[dict[str, Any]] = []
    total_scenes = 0
    total_words = 0

    for st in ordered_raw:
        scenes_out: list[dict[str, Any]] = []
        for s_idx, (ar_txt, lat_txt, de_txt, cap_de, backdrop, fx, gmap) in enumerate(st["scenes"]):
            merged = dict(global_gloss)
            merged.update(gmap)
            tokens = ar_txt.split()
            word_analyses = [_analyze_word(tok, i, tokens, merged) for i, tok in enumerate(tokens)]
            total_scenes += 1
            total_words += len(word_analyses)
            # Pick a featured discovery keyword for the top-right Visual-Novel toast!
            key_word = next(
                (w for w in word_analyses if w.get("root") not in ("حَرْف", "ضَمِير", "إِشَارَة", "—", "عَرَبِيّ", "مَوْصُول") and len(w.get("clean", "")) >= 3),
                word_analyses[0],
            )
            scenes_out.append(
                {
                    "index": s_idx,
                    "panel_caption_de": cap_de,
                    "backdrop": backdrop,
                    "ambient_fx": fx,
                    "ar": ar_txt,
                    "latin": lat_txt,
                    "de": de_txt,
                    "discovery_word": f"{key_word['ar']} ({key_word['de']})",
                    "discovery_root": key_word.get("root", "—"),
                    "discovery_scholar": key_word.get("semantic_source", "Ibn ʿAqīl · as-Suyūṭī"),
                    "words": word_analyses,
                }
            )
        stories_out.append(
            {
                "id": st["id"],
                "number": st["number"],
                "title_ar": st["title_ar"],
                "title_de": st["title_de"],
                "surah_ref": st["surah_ref"],
                "category_de": st["category_de"],
                "category_ar": st["category_ar"],
                "moral_ar": st["moral_ar"],
                "moral_de": st["moral_de"],
                "scenes": scenes_out,
            }
        )

    out = {
        "id": "arabic-quran-stories-visual-novel-30",
        "version": "12.0.0",
        "title_de": "Alle 30 Koran-Geschichten — Vollversionen im Visual-Novel-Kino",
        "title_ar": "جَمِيعُ قِصَصِ القُرْآنِ الكَرِيمِ (٣٠ قِصَّةً كَامِلَةً)",
        "stories_count": len(stories_out),
        "sentences_count": total_scenes,
        "words_count": total_words,
        "stories": stories_out,
    }
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {OUT_PATH}: {len(stories_out)} FULL Quranic stories, {total_scenes} animated scenes, {total_words} analyzed words!")


if __name__ == "__main__":
    main()
