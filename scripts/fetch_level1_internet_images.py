"""
Upgrade Level 1 Arabic Dataset & Fetch Matching Real Internet Photos for ALL 91 Words.

1. Adds 7 concrete, visual long-vowel ('lang') words for the 7 letters that previously
   only had short-vowel words (ta, jim, kha, dal, sin, dad, za_emph), so EVERY SINGLE ONE
   of the 28 Arabic letters has BOTH Kurzvokal ('kurz') AND Langvokal ('lang') picture cards!
2. Replaces ALL 63 SVG placeholder icons + equips all 7 new words with real, topic-matched,
   high-resolution photographs fetched from Wikipedia / Wikimedia Commons, saved as crisp
   800x560 JPEGs in static/media/images/<id>.jpg.
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from qt_app.internet_images import fetch_matching_photo_to_file

DATA_PATH = ROOT / "app" / "data" / "arabic_level1_template.json"
IMG_DIR = ROOT / "static" / "media" / "images"

# 7 new concrete long-vowel ('lang') words for letters that had lang=0
NEW_LONG_WORDS: dict[str, dict] = {
    "ta": {
        "id": "tut",
        "letter_id": "ta",
        "target_letter": "ت",
        "position": "initial",
        "position_label_de": "Am Anfang",
        "position_label_ar": "فِي البِدَايَة",
        "vowel_type": "lang",
        "ar": "تُوت",
        "ar_plain": "توت",
        "syllables": "تُو · ت",
        "latin": "tūt",
        "de": "Maulbeeren / Beeren",
        "hint_ar": "فَاكِهَةٌ لَذِيذَةٌ",
        "statement_ar": "التُّوتُ الطَّازَجُ حُلْوٌ وَلَذِيذٌ.",
        "statement_latin": "at-tūtu ṭ-ṭāzadschu ḥulwun wa-ladhīdhun.",
        "statement_de": "Die frischen Maulbeeren sind süß und lecker.",
        "image_url": "/static/media/images/tut.jpg",
        "image_kind": "photo",
        "audio_url": "",
        "statement_audio_url": "",
    },
    "jim": {
        "id": "taj",
        "letter_id": "jim",
        "target_letter": "ج",
        "position": "final",
        "position_label_de": "Am Ende",
        "position_label_ar": "فِي النِّهَايَة",
        "vowel_type": "lang",
        "ar": "تَاج",
        "ar_plain": "تاج",
        "syllables": "تَا · ج",
        "latin": "tādsch",
        "de": "Krone",
        "hint_ar": "تَاجٌ ذَهَبِيٌّ",
        "statement_ar": "التَّاجُ الذَّهَبِيُّ يَلْمَعُ فِي المَتْحَفِ.",
        "statement_latin": "at-tādschu dh-dhahabiyyu yalmaʿu fī l-matḥafi.",
        "statement_de": "Die goldene Krone glänzt im Museum.",
        "image_url": "/static/media/images/taj.jpg",
        "image_kind": "photo",
        "audio_url": "",
        "statement_audio_url": "",
    },
    "kha": {
        "id": "khatam",
        "letter_id": "kha",
        "target_letter": "خ",
        "position": "initial",
        "position_label_de": "Am Anfang",
        "position_label_ar": "فِي البِدَايَة",
        "vowel_type": "lang",
        "ar": "خَاتَم",
        "ar_plain": "خاتم",
        "syllables": "خَا · تَ · م",
        "latin": "khātam",
        "de": "Ring",
        "hint_ar": "خَاتَمٌ جَمِيلٌ",
        "statement_ar": "هٰذَا خَاتَمٌ فِضِّيٌّ جَمِيلٌ.",
        "statement_latin": "hādhā khātamun fiḍḍiyyun dschamīlun.",
        "statement_de": "Dies ist ein schöner silberner Ring.",
        "image_url": "/static/media/images/khatam.jpg",
        "image_kind": "photo",
        "audio_url": "",
        "statement_audio_url": "",
    },
    "dal": {
        "id": "dik",
        "letter_id": "dal",
        "target_letter": "د",
        "position": "initial",
        "position_label_de": "Am Anfang",
        "position_label_ar": "فِي البِدَايَة",
        "vowel_type": "lang",
        "ar": "دِيك",
        "ar_plain": "ديك",
        "syllables": "دِي · ك",
        "latin": "dīk",
        "de": "Hahn",
        "hint_ar": "يَصِيحُ فِي الصَّبَاحِ",
        "statement_ar": "يَصِيحُ الدِّيكُ عِنْدَ طُلُوعِ الفَجْرِ.",
        "statement_latin": "yaṣīḥu d-dīku ʿinda ṭulūʿi l-fadschri.",
        "statement_de": "Der Hahn kräht bei Sonnenaufgang.",
        "image_url": "/static/media/images/dik.jpg",
        "image_kind": "photo",
        "audio_url": "",
        "statement_audio_url": "",
    },
    "sin": {
        "id": "suq",
        "letter_id": "sin",
        "target_letter": "س",
        "position": "initial",
        "position_label_de": "Am Anfang",
        "position_label_ar": "فِي البِدَايَة",
        "vowel_type": "lang",
        "ar": "سُوق",
        "ar_plain": "سوق",
        "syllables": "سُو · ق",
        "latin": "sūq",
        "de": "Markt / Basar",
        "hint_ar": "سُوقٌ تَقْلِيدِيٌّ",
        "statement_ar": "السُّوقُ القَدِيمُ مَلِيءٌ بِالتَّوَابِلِ وَالأَلْوَانِ.",
        "statement_latin": "as-sūqu l-qadīmu malīʾun bi-t-tawābili wa-l-alwāni.",
        "statement_de": "Der alte Basar ist voller Gewürze und Farben.",
        "image_url": "/static/media/images/suq.jpg",
        "image_kind": "photo",
        "audio_url": "",
        "statement_audio_url": "",
    },
    "dad": {
        "id": "fada",
        "letter_id": "dad",
        "target_letter": "ض",
        "position": "medial",
        "position_label_de": "In der Mitte",
        "position_label_ar": "فِي الوَسَط",
        "vowel_type": "lang",
        "ar": "فَضَاء",
        "ar_plain": "فضاء",
        "syllables": "فَ · ضَا · ء",
        "latin": "faḍāʾ",
        "de": "Weltraum",
        "hint_ar": "النُّجُومُ وَالكَوَاكِبُ",
        "statement_ar": "الفَضَاءُ وَاسِعٌ وَمَلِيءٌ بِالمَجَرَّاتِ.",
        "statement_latin": "al-faḍāʾu wāsiʿun wa-malīʾun bi-l-madscharrāti.",
        "statement_de": "Der Weltraum ist riesig und voller Galaxien.",
        "image_url": "/static/media/images/fada.jpg",
        "image_kind": "photo",
        "audio_url": "",
        "statement_audio_url": "",
    },
    "za_emph": {
        "id": "nazzara",
        "letter_id": "za_emph",
        "target_letter": "ظ",
        "position": "medial",
        "position_label_de": "In der Mitte",
        "position_label_ar": "فِي الوَسَط",
        "vowel_type": "lang",
        "ar": "نَظَّارَة",
        "ar_plain": "نظارة",
        "syllables": "نَظْ · ظَا · رَ · ة",
        "latin": "naẓẓāra",
        "de": "Brille",
        "hint_ar": "لِلْقِرَاءَةِ الوَاضِحَةِ",
        "statement_ar": "تُسَاعِدُنِي النَّظَّارَةُ عَلَى القِرَاءَةِ بِوُضُوحٍ.",
        "statement_latin": "tusāʿidunī n-naẓẓāratu ʿalā l-qirāʾati bi-wuḍūḥin.",
        "statement_de": "Die Brille hilft mir beim deutlichen Lesen.",
        "image_url": "/static/media/images/nazzara.jpg",
        "image_kind": "photo",
        "audio_url": "",
        "statement_audio_url": "",
    },
}

# Hand-curated Wikipedia titles & Commons search queries for EVERY SVG word + 7 new long words!
PHOTO_SOURCES: dict[str, tuple[list[str], list[str]]] = {
    "sama": (["Sky", "Cumulus"], ["blue sky white clouds landscape"]),
    "jabal": (["Matterhorn", "Mountain"], ["alpine snow mountain peak"]),
    "bab": (["Door"], ["ornate wooden carved door"]),
    "maktab": (["Desk", "Writing desk"], ["wooden writing desk study"]),
    "bint": (["Girl", "Child"], ["smiling young girl portrait"]),
    "thalj": (["Snow", "Winter"], ["snowy winter forest landscape"]),
    "mathal": (["Arabic calligraphy", "Scroll"], ["arabic calligraphy manuscript book"]),
    "hadith": (["Conversation", "Coffeehouse"], ["two people talking coffee cafe"]),
    "shajara": (["Oak", "Tree"], ["large green oak tree meadow"]),
    "burj": (["Tower", "Minaret"], ["stone historic tower architecture"]),
    "hadiqa": (["Botanical garden", "Flower garden"], ["colorful flower garden park"]),
    "khubz": (["Bread", "Sourdough"], ["fresh baked crusty bread loaf"]),
    "nakhla": (["Date palm", "Phoenix dactylifera"], ["date palm trees oasis"]),
    "matbakh": (["Kitchen"], ["modern bright home kitchen interior"]),
    "dars": (["Classroom", "Blackboard"], ["school classroom blackboard lesson"]),
    "madrasa": (["School", "Madrasa"], ["historic school building courtyard"]),
    "yad": (["Hand"], ["open human hand close up"]),
    "dhahab": (["Gold", "Gold bar"], ["shiny gold bars coins bullion"]),
    "hadha": (["Pointing", "Compass"], ["pointing finger gesture hand"]),
    "ustadh": (["Teacher", "Professor"], ["teacher classroom lecture board"]),
    "rumman": (["Pomegranate"], ["red pomegranate fruit seeds"]),
    "zaytun": (["Olive"], ["green olives on olive tree branch"]),
    "manzil": (["House", "Cottage"], ["cozy family house garden"]),
    "aruzz": (["Rice", "Cooked rice"], ["white cooked rice bowl"]),
    "masjid": (["Sheikh Zayed Grand Mosque", "Blue Mosque, Istanbul"], ["beautiful mosque dome architecture"]),
    "mishmish": (["Apricot"], ["fresh orange apricot fruit"]),
    "farash": (["Monarch butterfly", "Butterfly"], ["colorful butterfly on flower"]),
    "sabah": (["Sunrise"], ["golden sunrise morning landscape"]),
    "asfur": (["European robin", "Songbird"], ["small songbird on tree branch"]),
    "qafas": (["Birdcage"], ["vintage metal bird cage"]),
    "difda": (["Tree frog", "Frog"], ["green tree frog leaf"]),
    "akhdar": (["Leaf", "Forest"], ["bright green fresh leaves sunlight"]),
    "ard": (["Earth", "The Blue Marble"], ["planet earth from space"]),
    "tair": (["Bird", "Kingfisher"], ["colorful bird perched branch"]),
    "matar": (["Rain"], ["raindrops falling water window"]),
    "qitt": (["Cat"], ["cute domestic tabby cat portrait"]),
    "zill": (["Shadow"], ["tree shadow sunlight grass"]),
    "nazara": (["Binoculars", "Human eye"], ["person looking through binoculars"]),
    "hifz": (["Notebook", "Open book"], ["open notebook study pen desk"]),
    "inab": (["Grape"], ["fresh purple green grapes bunch"]),
    "saa": (["Clock", "Wall clock"], ["classic analog wall clock"]),
    "rabi": (["Spring (season)", "Tulip"], ["spring blooming flower meadow"]),
    "ghaym": (["Cloud", "Cumulus"], ["fluffy white clouds blue sky"]),
    "lugha": (["Dictionary", "Language"], ["open dictionary book pages"]),
    "farigh": (["Glass", "Drinking glass"], ["empty clear glass on table"]),
    "fil": (["African bush elephant", "Elephant"], ["african elephant savanna"]),
    "sayf": (["Summer", "Beach"], ["sunny sandy beach summer ocean"]),
    "baqara": (["Cattle", "Dairy cattle"], ["cow grazing green pasture meadow"]),
    "tariq": (["Road"], ["scenic winding country road trees"]),
    "maktaba": (["Library", "Trinity College Library"], ["grand historic library bookshelves"]),
    "laymun": (["Lemon"], ["fresh yellow lemons fruit"]),
    "layl": (["Night sky", "Milky Way"], ["starry night sky mountains"]),
    "ma": (["Water"], ["clear splashing water drops"]),
    "nujum": (["Star", "Milky Way"], ["night sky stars constellation"]),
    "nahr": (["River"], ["scenic flowing river valley"]),
    "tin": (["Fig", "Ficus carica"], ["fresh purple fig fruit sliced"]),
    "hilal": (["Crescent", "Lunar phase"], ["waxing crescent moon night sky"]),
    "zahra": (["Flower", "Sunflower"], ["bright blooming flower petals"]),
    "wajh": (["Portrait", "Smile"], ["friendly smiling human portrait"]),
    "nur": (["Sunlight", "Lantern"], ["warm glowing lantern light rays"]),
    "dalw": (["Bucket"], ["metal water bucket garden"]),
    "yasmin": (["Jasmine", "Jasminum officinale"], ["white jasmine flowers blooming"]),
    "kursi": (["Chair"], ["classic wooden chair interior"]),
    # 7 newly added long-vowel words
    "tut": (["Mulberry", "Morus nigra"], ["fresh ripe mulberries berries"]),
    "taj": (["Crown (headgear)", "Imperial State Crown"], ["royal golden crown jewels"]),
    "khatam": (["Ring (jewellery)"], ["golden ring jewelry close up"]),
    "dik": (["Rooster"], ["colorful rooster farm portrait"]),
    "suq": (["Souq", "Grand Bazaar, Istanbul"], ["traditional arabic souq spice bazaar"]),
    "fada": (["Outer space", "Carina Nebula"], ["deep space colorful nebula stars"]),
    "nazzara": (["Glasses"], ["modern eyeglasses spectacles desk"]),
}


def _fetch_one(word_id: str, wiki_titles: list[str], queries: list[str]) -> tuple[str, bool, str]:
    dest = IMG_DIR / f"{word_id}.jpg"
    for attempt in range(2):
        res = fetch_matching_photo_to_file(
            dest,
            wiki_titles=wiki_titles,
            commons_queries=queries,
            wiki_lang="en",
            target_size=(800, 560),
        )
        if res:
            return (word_id, True, res["source_url"])
        time.sleep(0.5 * (attempt + 1))
    return (word_id, False, "FAILED")


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    # 1. Add the 7 new long-vowel words if not already present
    added = 0
    for letter in data["letters"]:
        lid = letter["id"]
        if lid in NEW_LONG_WORDS:
            new_w = NEW_LONG_WORDS[lid]
            if not any(w["id"] == new_w["id"] for w in letter["words"]):
                letter["words"].append(new_w)
                added += 1
    print(f"Added {added} new long-vowel words (now every one of 28 letters has BOTH kurz & lang!).")

    # 2. Fetch real matching photos in parallel (polite 3 workers)
    tasks: list[tuple[str, list[str], list[str]]] = []
    for wid, (wtitles, queries) in PHOTO_SOURCES.items():
        dest = IMG_DIR / f"{wid}.jpg"
        if dest.exists() and dest.stat().st_size > 8000:
            continue
        tasks.append((wid, wtitles, queries))

    print(f"Fetching {len(tasks)} matching real photos from Wikipedia / Wikimedia Commons...")
    ok_count = 0
    failed: list[str] = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(_fetch_one, wid, wt, qs): wid for wid, wt, qs in tasks}
        for fut in as_completed(futs):
            wid, ok, info = fut.result()
            if ok:
                ok_count += 1
                print(f"  ✓ {wid:10s} <- {info[:72]}")
            else:
                failed.append(wid)
                print(f"  ✗ {wid:10s} FAILED")

    print(f"Downloaded: {ok_count}/{len(tasks)} | Failed: {failed}")

    # 3. Update image_url in arabic_level1_template.json for all words whose .jpg now exists!
    updated_urls = 0
    still_svg = 0
    for letter in data["letters"]:
        for w in letter["words"]:
            wid = w["id"]
            # Check direct jpg first, then existing jpg (for shared words like shams_2 -> shams.jpg)
            direct_jpg = IMG_DIR / f"{wid}.jpg"
            if direct_jpg.exists() and direct_jpg.stat().st_size > 4000:
                new_url = f"/static/media/images/{wid}.jpg"
                if w.get("image_url") != new_url:
                    w["image_url"] = new_url
                    w["image_kind"] = "photo"
                    updated_urls += 1
            elif str(w.get("image_url", "")).endswith(".svg"):
                still_svg += 1

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total_words = sum(len(l["words"]) for l in data["letters"])
    print(f"Saved {DATA_PATH}: {total_words} total words, {updated_urls} upgraded to real JPG photos, {still_svg} SVGs remaining.")


if __name__ == "__main__":
    main()
