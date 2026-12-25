"""Bilingual (DE <-> AR) UI strings, Arabic letter highlighting, and local asset resolution."""

from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

I18N: dict[str, dict[str, str]] = {
    "de": {
        "windowTitle": "Bayan (بيان) · Arabisch lernen — Python Qt Desktop",
        "brandTitle": "Bayan · Arabisch lernen",
        "brandSub": "Stufe 1 · Offline-First Qt · Hören · Sehen · Sprechen",
        "navArt": "1  Artikulation",
        "navCarousel": "2  Karussell",
        "navPairs": "3  Wortpaare",
        "navQuiz": "4  Üben && Quiz",
        "navStudio": "5  Template && ZIP",
        "slowToggle": "0,65× Langsam",
        "netOff": "Offline-Modus",
        "netOn": "Netzwerk: AN (Optional)",
        "artTitle": "Schritt 1 · Artikulation, Buchstabenformen & Schreiben",
        "artSub": "Trainiere zuerst alle 28 Laute mit Mundraum-Diagramm, Nachzeichen-Feld, 4 Formen sowie Kurz- und Langvokalen.",
        "allZones": "Alle (28)",
        "listenLetter": "Laut hören",
        "openCarousel": "Im Karussell →",
        "masterYes": "Gemeistert ✓",
        "masterNo": "Als gelernt markieren",
        "makhraj": "Artikulationsort (Makhraj)",
        "howTo": "So sprichst du den Laut aus",
        "tip": "Merkhilfe & Deutsch-Vergleich",
        "formsTitle": "Buchstabenformen nach Position",
        "vowelsTitle": "Kurzvokale & Langvokale (klicken zum Hören)",
        "playAllVowels": "Alle abspielen",
        "shortVowels": "Kurzvokale (Harakat · kurzer Takt)",
        "longVowels": "Langvokale (Madd · doppelte Dehnung)",
        "writeTitle": "Schreibübung · Buchstabe nachzeichnen",
        "clearCanvas": "Löschen",
        "posWordsTitle": "Wörter nach Position (Anfang · Mitte · Ende)",
        "carouselTitle": "Hören · Sehen · Sprechen — Großbild-Karussell",
        "allLetters": "Alle 28 Buchstaben",
        "allPositions": "Alle Positionen",
        "allVowels": "Kurz- & Langvokale",
        "posInitial": "Am Anfang",
        "posMedial": "In der Mitte",
        "posFinal": "Am Ende",
        "vowelShort": "Kurzvokal",
        "vowelLong": "Langvokal",
        "reset": "Zurücksetzen",
        "prev": "← Zurück",
        "next": "Weiter →",
        "fullscreen": "Großbild",
        "statementTitle": "AUSSAGE · BEISPIELSATZ",
        "listenStatement": "Aussage hören",
        "hear": "Hören",
        "see": "Sehen",
        "speak": "Sprechen",
        "listenWord": "Wort anhören",
        "listenSlow": "Langsam (0,65×)",
        "highlightLetter": "Buchstabe markieren",
        "artTip": "Artikulations-Tipp",
        "recordVoice": "Nachsprechen aufnehmen",
        "stopRecord": "Aufnahme stoppen",
        "playRec": "Eigene Aufnahme hören",
        "pairsTitle": "Wortpaare & Gruppen nach Buchstabe auswählen",
        "pairsSub": "Wähle Buchstaben, Positionen, Vokale und Minimalpaare — und starte dein eigenes Lern-Karussell.",
        "launchCustom": "Auswahl im Karussell starten →",
        "grp1": "Lektion 1 (ا ب ت ث)",
        "grpThroat": "Rachenlaute",
        "grpEmph": "Emphatische",
        "clearSel": "Auswahl leeren",
        "comparePair": "A ↔ B im Wechsel hören",
        "includePair": "Für Karussell wählen",
        "catAll": "Alle Paare",
        "catVowel": "Kurz ↔ Lang",
        "catArt": "Artikulation",
        "quizTitle": "Interaktives Arabisch-Quiz & Hörtraining",
        "qAudioImg": "Hör- && Bilder-Quiz",
        "qPos": "Buchstaben-Position",
        "qPairs": "Kurz/Lang && Minimalpaare",
        "nextQuestion": "Nächste Frage →",
        "playPrompt": "Wort abspielen",
        "studioTitle": "Template, lokale Medien & ZIP-Update (Offline-First)",
        "studioMediaBox": "Bild & Aussprache laden (100 % Offline aus Datei oder Mikrofon)",
        "pickImg": "Bild aus Datei wählen…",
        "pickAudio": "Audio aus Datei wählen…",
        "recSaveAudio": "Direkt einsprechen && speichern",
        "addWordBox": "Neues Wort & Aussage zum Template hinzufügen",
        "saveWord": "Wort im Template speichern",
        "zipBox": "Programm per ZIP aktualisieren & Backups (Offline)",
        "installLocalZip": "Lokales Update-ZIP installieren…",
        "exportReleaseZip": "Release-ZIP exportieren…",
        "exportJson": "Template JSON exportieren…",
        "importJson": "Template JSON importieren…",
        "rollback": "Wiederherstellen",
        "netBox": "Optionale Netzwerk-Funktionen (Standard: AUS)",
        "netDisabledHint": "Netzwerk-Modus ist deaktiviert. Aktiviere oben „Netzwerk: AN (Optional)“, um Dateien/ZIPs per URL zu laden oder den optionalen Web-Server zu starten.",
        "fetchImgUrl": "Bild von URL laden",
        "fetchAudioUrl": "Audio von URL laden",
        "updateZipUrl": "Update-ZIP von URL installieren",
        "startWebBtn": "Optionalen Web-Server starten (Port 8000)",
        "stopWebBtn": "Optionalen Web-Server stoppen",
    },
    "ar": {
        "windowTitle": "بَيَان · تَعَلُّمُ اللُّغَةِ العَرَبِيَّةِ — تطبيق بايثون Qt",
        "brandTitle": "بَيَان · تَعَلُّمُ العَرَبِيَّة",
        "brandSub": "المستوى الأوّل · يعمل دون إنترنت · الاستماع · المشاهدة · النطق",
        "navArt": "١  المخارج",
        "navCarousel": "٢  العرض الدوّار",
        "navPairs": "٣  الأزواج",
        "navQuiz": "٤  الاختبار",
        "navStudio": "٥  القالب وZIP",
        "slowToggle": "بطيء 0.65×",
        "netOff": "وضع دون إنترنت",
        "netOn": "الشبكة: مفعّلة (اختياري)",
        "artTitle": "الخطوة ١ · مخارج الحروف وأشكالها والكتابة",
        "artSub": "تدرّب أوّلاً على الحروف الـ ٢٨ بالرسم التشريحي، ولوحة الكتابة، والأشكال الأربعة، والحركات والمدود.",
        "allZones": "الكلّ (٢٨)",
        "listenLetter": "استمع للصوت",
        "openCarousel": "في العرض الدوّار ←",
        "masterYes": "تمّ إتقانه ✓",
        "masterNo": "تحديد كمُتقَن",
        "makhraj": "مَخْرَجُ الحَرْف",
        "howTo": "كيف تنطق الحرف بطريقة صحيحة؟",
        "tip": "نصيحة تدريبية",
        "formsTitle": "أشكال الحرف حسب موضعه في الكلمة",
        "vowelsTitle": "الحركات القصيرة والمدود الطويلة (انقر للاستماع)",
        "playAllVowels": "تشغيل الكلّ",
        "shortVowels": "الحركات القصيرة (الفتحة · الكسرة · الضمة · السكون)",
        "longVowels": "حروف المدّ الطويلة (الألف · الياء · الواو)",
        "writeTitle": "تدريب الكتابة · ارسم الحرف بيدك",
        "clearCanvas": "مسح اللوحة",
        "posWordsTitle": "كلمات الحرف (فِي البِدَايَة · فِي الوَسَط · فِي النِّهَايَة)",
        "carouselTitle": "الاستماع · المشاهدة · النطق — العرض الدوّار الكبير",
        "allLetters": "جميع الحروف (٢٨)",
        "allPositions": "جميع المواضع",
        "allVowels": "القصيرة والمدود",
        "posInitial": "فِي البِدَايَة",
        "posMedial": "فِي الوَسَط",
        "posFinal": "فِي النِّهَايَة",
        "vowelShort": "حَرَكَة قَصِيرَة",
        "vowelLong": "مَدّ طَوِيل",
        "reset": "إعادة تعيين",
        "prev": "السابق →",
        "next": "← التالي",
        "fullscreen": "تكبير الصورة",
        "statementTitle": "العِبَارَة · الجُمْلَةُ التَّوْضِيحِيَّة",
        "listenStatement": "استمع للعبارة",
        "hear": "الاستماع",
        "see": "المشاهدة",
        "speak": "النطق",
        "listenWord": "استمع للكلمة",
        "listenSlow": "بطيء (0.65×)",
        "highlightLetter": "تمييز الحرف المقصود",
        "artTip": "تلميح المخرج",
        "recordVoice": "سجّل نطقك للمقارنة",
        "stopRecord": "إيقاف التسجيل",
        "playRec": "استمع لتسجيلك",
        "pairsTitle": "اختيار أزواج الكلمات والمجموعات حسب الحرف",
        "pairsSub": "اختر الحروف والمواضع والحركات والمدود وأزواج النطق لبدء عرض دوّار مخصّص.",
        "launchCustom": "ابدأ العرض الدوّار لاختيارك ←",
        "grp1": "الدرس ١ (ا ب ت ث)",
        "grpThroat": "حروف الحلق",
        "grpEmph": "حروف الإطباق",
        "clearSel": "مسح الاختيار",
        "comparePair": "استمع للكلمتين بالتتابع",
        "includePair": "إضافة للعرض الدوّار",
        "catAll": "جميع الأزواج",
        "catVowel": "قصير ↔ طويل",
        "catArt": "المخارج",
        "quizTitle": "الاختبار التفاعلي والتدريب السمعي",
        "qAudioImg": "اختبار الاستماع والصور",
        "qPos": "موضع الحرف في الكلمة",
        "qPairs": "ثنائيات القصير والطويل",
        "nextQuestion": "السؤال التالي ←",
        "playPrompt": "تشغيل الصوت",
        "studioTitle": "القالب والوسائط المحلية والتحديث عبر ZIP (دون إنترنت)",
        "studioMediaBox": "تحميل صورة ونطق للكلمة (محلياً من الجهاز أو الميكروفون)",
        "pickImg": "اختيار صورة من الجهاز…",
        "pickAudio": "اختيار ملف صوتي…",
        "recSaveAudio": "تسجيل الصوت وحفظه مباشرةً",
        "addWordBox": "إضافة كلمة وعبارة جديدة إلى القالب",
        "saveWord": "حفظ الكلمة في القالب",
        "zipBox": "تحديث البرنامج عبر ZIP والنسخ الاحتياطية (دون إنترنت)",
        "installLocalZip": "تثبيت تحديث ZIP من الجهاز…",
        "exportReleaseZip": "تصدير حزمة ZIP…",
        "exportJson": "تصدير القالب JSON…",
        "importJson": "استيراد قالب JSON…",
        "rollback": "استعادة",
        "netBox": "ميزات الشبكة الاختيارية (معطّلة افتراضياً)",
        "netDisabledHint": "وضع دون إنترنت مفعّل. فعّل «الشبكة: مفعّلة (اختياري)» من الأعلى لتحميل الصور أو التحديثات عبر رابط أو تشغيل خادم الويب.",
        "fetchImgUrl": "تحميل صورة من رابط",
        "fetchAudioUrl": "تحميل صوت من رابط",
        "updateZipUrl": "تحديث عبر رابط ZIP",
        "startWebBtn": "تشغيل خادم الويب الاختياري (منفذ 8000)",
        "stopWebBtn": "إيقاف خادم الويب الاختياري",
    },
}


def tr(lang: str, key: str) -> str:
    return I18N.get(lang, I18N["de"]).get(key, I18N["de"].get(key, key))


def resolve_media_path(url_or_path: str) -> Path | None:
    """Resolve '/static/media/...' or relative paths to local filesystem Path."""
    if not url_or_path:
        return None
    p = Path(url_or_path)
    if p.is_absolute() and p.exists():
        return p
    cleaned = url_or_path.lstrip("/")
    candidate = ROOT / cleaned
    if candidate.exists():
        return candidate
    return None


DIACRITIC_RE = re.compile(r"[\u064B-\u065F\u0670]")
ALIF_VARIANTS = {"ا", "أ", "إ", "آ"}


def highlight_arabic_html(word: str, target_letter: str, enabled: bool = True) -> str:
    """Return rich-text HTML highlighting target_letter inside a vocalized Arabic word."""
    if not enabled or not target_letter or len(target_letter) > 2:
        return html.escape(word)
    is_alif = target_letter == "ا"
    chars = list(word)
    out: list[str] = []
    i = 0
    while i < len(chars):
        ch = chars[i]
        cluster = ch
        j = i + 1
        while j < len(chars) and DIACRITIC_RE.match(chars[j]):
            cluster += chars[j]
            j += 1
        match = (ch in ALIF_VARIANTS) if is_alif else (ch == target_letter)
        esc = html.escape(cluster)
        if match:
            out.append(f'<span style="color:#B45309; text-decoration:underline;">{esc}</span>')
        else:
            out.append(esc)
        i = j
    return "".join(out)
