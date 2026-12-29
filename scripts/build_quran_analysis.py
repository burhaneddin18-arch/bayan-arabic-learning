"""Builds the word cards of the Quran stories from scripts/data/quran_words.txt.

Every sentence was analysed by hand, one entry per word: meaning;root;form;role
  ;role or ;      same word as before, only its role is new
  =12.3           same sentence as before
  <T> <U> <R>     phrases that many stories share
Form: [prefixes.]type[+suffix], e.g. w.v3ms+3fs. The tables below list all codes.
The script stops when case endings in the text contradict the given role.

    python3 scripts/build_quran_analysis.py            # check and write
    python3 scripts/build_quran_analysis.py --check    # check only
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.arabic import phrase_latin, romanize  # noqa: E402

STORIES = ROOT / "app" / "data" / "arabic_quran_stories.json"
SOURCE = Path(__file__).parent / "data" / "quran_words.txt"

MACROS = {
    "<T>": "beginnt;بدأ;i3fs|die Geschichte;قصص;nf;s",
    "<R>": "mit einer Botschaft;رسل;b.nf|klar;وضح;agf;a|die ruft;دعو;i3fs;r|die Herzen;قلب;np;o|zu;;p|dem Guten;خير;n;p"
           "|und dem Glauben;أمن;w.vn;co",
    "<U>": "und so;;w.adv|blieb;بقي;v3fs|diese;;dem;s|Geschichte;قصص;nf;ap|als Licht;نور;n;h|das leitet;هدي;i3ms;r"
           "|den Leser;قرأ;ag;o|in;;p|jeder;كلل;n;p|Zeit;زمن;n;g",
}
PREFIXES = {
    "w": ("وَ", "und"), "f": ("فَ", "da, so"), "b": ("بِ", "mit, in, durch"), "l": ("لِ", "für, damit"),
    "k": ("كَ", "wie"), "q": ("أَ", "Fragewort: ob?"), "z": ("سَ", "wird (Zukunft)"),
}
PERSONS = {
    "1s": "ich", "1p": "wir", "2ms": "du (m.)", "2fs": "du (w.)", "2mp": "ihr", "3ms": "er", "3fs": "sie (w. Einzahl)",
    "3md": "sie beide", "3fd": "sie beide (w.)", "3mp": "sie (Mehrzahl)",
}
OBJECT = {"1s": "mich/mir", "1p": "uns", "2ms": "dich/dir", "2mp": "euch", "3ms": "ihn/ihm", "3fs": "sie/ihr",
          "3md": "sie beide", "3mp": "sie/ihnen"}
OWNER = {"1s": "mein", "1p": "unser", "2ms": "dein", "2mp": "euer", "3ms": "sein", "3fs": "ihr", "3md": "ihrer beider",
         "3mp": "ihr (Mehrzahl)"}
SUFFIX_AR = {"1s": "ي", "1p": "نَا", "2ms": "كَ", "2mp": "كُمْ", "3ms": "هُ", "3fs": "هَا", "3md": "هُمَا", "3mp": "هُمْ"}
TENSES = {"v": ("Vergangenheit", "فِعْلٌ مَاضٍ"), "i": ("Gegenwart", "فِعْلٌ مُضَارِعٌ"), "c": ("Befehl", "فِعْلُ أَمْرٍ")}
NOMINAL = {
    "n": ("Nomen", "اِسْمٌ"), "a": ("Adjektiv", "صِفَةٌ"), "vn": ("Verbalnomen", "مَصْدَرٌ"),
    "ag": ("Aktives Partizip", "اِسْمُ فَاعِلٍ"), "pt": ("Passives Partizip", "اِسْمُ مَفْعُولٍ"),
    "el": ("Steigerungsform", "اِسْمُ تَفْضِيلٍ"), "e": ("Eigenname", "اِسْمُ عَلَمٍ"), "num": ("Zahlwort", "عَدَدٌ"),
}
NUMBER = {"": "", "f": ", weiblich", "p": ", Mehrzahl", "d": ", Zweizahl"}
OTHER = {
    "p": ("Präposition", "حَرْفُ جَرٍّ"), "pa": ("Partikel", "حَرْفٌ"), "neg": ("Verneinung", "حَرْفُ نَفْيٍ"),
    "con": ("Verbindungswort", "أَدَاةُ رَبْطٍ"), "rel": ("Relativwort", "اِسْمٌ مَوْصُولٌ"),
    "dem": ("Zeigewort", "اِسْمُ إِشَارَةٍ"), "pro": ("Pronomen", "ضَمِيرٌ"), "int": ("Fragewort", "اِسْمُ اِسْتِفْهَامٍ"),
    "adv": ("Umstandswort", "ظَرْفٌ"), "voc": ("Anrufwort", "حَرْفُ نِدَاءٍ"),
}
# role: (short name, Arabic term, case, explanation)
ROLES = {
    "s": ("Subjekt", "فَاعِلٌ", "u", "Wer handelt? Gehört zum Verb {v}."),
    "ns": ("Subjekt eines Passivverbs", "نَائِبُ فَاعِلٍ", "u", "Mit wem geschieht es? Gehört zum Verb {v}."),
    "o": ("Objekt", "مَفْعُولٌ بِهِ", "a", "Wen oder was? Gehört zu {v}."),
    "o2": ("Zweites Objekt", "مَفْعُولٌ بِهِ ثَانٍ", "a", "Ergänzt das erste Objekt von {v}."),
    "m": ("Satzthema", "مُبْتَدَأٌ", "u", "Worüber etwas gesagt wird."),
    "x": ("Satzaussage", "خَبَرٌ", "u", "Was über das Satzthema gesagt wird."),
    "ks": ("Subjekt von كَانَ oder einem ähnlichen Verb", "اِسْمُ كَانَ", "u", "Wer oder was etwas ist, war oder wurde."),
    "kx": ("Aussage zu كَانَ oder einem ähnlichen Verb", "خَبَرُ كَانَ", "a", "Was jemand oder etwas ist, war oder wurde."),
    "is": ("Satzthema nach إِنَّ oder einem verwandten Wort", "اِسْمُ إِنَّ", "a", "Steht nach diesen Wörtern im Akkusativ."),
    "ix": ("Satzaussage nach إِنَّ oder einem verwandten Wort", "خَبَرُ إِنَّ", "u", "Was über das Satzthema gesagt wird."),
    "g": ("Zweites Glied einer Genitivverbindung", "مُضَافٌ إِلَيْهِ", "i", "Bestimmt {prev} näher."),
    "p": ("Nach einer Präposition", "اِسْمٌ مَجْرُورٌ", "i", "Präpositionen verlangen den Genitiv."),
    "a": ("Beifügung", "نَعْتٌ", "=", "Beschreibt {t} und steht im selben Fall."),
    "ap": ("Nähere Bezeichnung", "بَدَلٌ", "=", "Nennt dasselbe wie das Wort davor genauer."),
    "em": ("Verstärkung", "تَوْكِيدٌ", "=", "Bekräftigt das Wort davor."),
    "co": ("Mit وَ angereiht", "مَعْطُوفٌ", "=", "Hat dieselbe Aufgabe wie das Satzglied davor."),
    "h": ("Zustandsangabe", "حَالٌ", "a", "Wie oder als was? Beschreibt den Zustand bei der Handlung."),
    "t": ("Orts- oder Zeitangabe", "ظَرْفٌ", "a", "Wo oder wann?"),
    "tm": ("Nähere Bestimmung", "تَمْيِيزٌ", "a", "Sagt, was gezählt oder in welcher Hinsicht verglichen wird."),
    "mm": ("Verstärkendes Verbalnomen", "مَفْعُولٌ مُطْلَقٌ", "a", "Bekräftigt eine Handlung oder beschreibt sie näher."),
    "mr": ("Grund", "مَفْعُولٌ لِأَجْلِهِ", "a", "Warum? Nennt den Grund der Handlung."),
    "voc": ("Anrede", "مُنَادًى", "", "Wird hier angesprochen."),
    "ex": ("Ausnahme nach إِلَّا", "مُسْتَثْنًى", "", "Nennt, was ausgenommen ist."),
    "nj": ("Verneintes Nomen nach لَا", "اِسْمُ لَا", "", "«Gar kein»: لَا verneint die ganze Gattung."),
    "r": ("Beschreibender Nebensatz", "جُمْلَةُ نَعْتٍ", "", "Beschreibt das Nomen davor wie ein deutscher Relativsatz."),
    "hc": ("Begleitende Handlung", "جُمْلَةُ حَالٍ", "", "Geschieht gleichzeitig mit der Haupthandlung oder beschreibt sie."),
    "sj": ("Verb im Konjunktiv", "مَنْصُوبٌ", "", "Das Wort davor oder لِ (damit) verlangt diese Form."),
    "jj": ("Verb im Jussiv", "مَجْزُومٌ", "", "Steht nach لَمْ (nicht, Vergangenheit) oder dem verbietenden لَا."),
}
CASES = {"u": ("Nominativ", "مَرْفُوعٌ"), "a": ("Akkusativ", "مَنْصُوبٌ"), "i": ("Genitiv", "مَجْرُورٌ")}
# Spelling slips in the sentences: same sound, correct marks
SPELLING = (("وَاجهَ", "وَاجَهَ"), ("الهادِئَةِ", "الهَادِئَةِ"), ("فَاِطْمَأَنَّتِ", "فَاطْمَأَنَّتِ"),
            ("فَاِسْتَبْشَرَ", "فَاسْتَبْشَرَ"), ("كَانَتْ السَّيِّدَةُ", "كَانَتِ السَّيِّدَةُ"),
            ("بُسْتَانُهُمْ المَحْرُومُ", "بُسْتَانُهُمُ المَحْرُومُ"))
# Case that the ending cannot show or shows differently (words without full inflection)
HIDDEN_OK = re.compile(r"[ىا]$")

FORM_RE = re.compile(r"^((?:[wfblkqz]\.)*)(p?)([vic])?(\d\w{1,2})?(?:([a-z]+))?(?:\+(\w+))?$")
MARKS = re.compile(r"[\u064b-\u0652\u0670]")
PUNCT = re.compile(r"[^\u0621-\u0652\u0670]")


def bare(word: str) -> str:
    return MARKS.sub("", PUNCT.sub("", word))


def parse_form(form: str) -> dict:
    body, _, suffix = form.partition("+")
    *prefixes, kind = body.split(".")
    verb = re.fullmatch(r"(p?)([vic])(\d\w{1,2})", kind)
    out = {"prefixes": prefixes, "suffix": suffix, "verb": bool(verb), "nominal": False, "kind": kind}
    if verb:
        out |= {"passive": bool(verb[1]), "tense": verb[2], "person": verb[3]}
        assert verb[3] in PERSONS, form
    elif kind in OTHER:
        pass
    else:
        base = kind if kind in NOMINAL else kind[:-1]
        assert base in NOMINAL and (kind == base or kind[-1] in NUMBER), form
        out |= {"nominal": True, "base": base, "number": "" if kind == base else kind[-1]}
    assert all(p in PREFIXES for p in prefixes) and (not suffix or suffix in OBJECT), form
    return out


def read_source() -> dict[str, list[list[str]]]:
    sentences: dict[str, list[list[str]]] = {}
    key = ""
    for line in SOURCE.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            key = line[2:].strip()
        elif line.startswith("="):
            sentences[key] = [["=", line[1:].strip()]]
        elif line.strip():
            for name, text in MACROS.items():
                line = line.replace(name, text)
            sentences[key] = [t.split(";") for t in line.split("|")]
    return sentences


def ending(word: str, form: dict) -> str:
    """Visible case: u, a, i or empty when the ending does not show it."""
    w = PUNCT.sub("", word).replace("ّ", "")
    if form["suffix"]:
        w = re.sub("(هُمَا|هِمَا|هُمُ|هُمْ|هِمُ|هِمْ|كُمْ|كُمُ|هَا|نَا|كَ|هُ|هِ|يَ|ي)$", "", w)
        if form["suffix"] == "1s":
            return ""
    number = form.get("number")
    if number == "p" and re.search("َاتِ$|َاتٍ$", w):
        return "a/i"  # sound feminine plural
    if number in ("d", "p") and re.search("(َانِ|َا|ُونَ|ُو|َيْنِ|َيْ|َيِ|ِينَ|ِي)$", w):
        if re.search("(َانِ|َا|ُونَ|ُو)$", w):
            return "u"
        if re.search("(َيْنِ|َيْ|َيِ|ِينَ|ِي)$", w):
            return "a/i"
    if re.search("[ىا]$", w) and not w.endswith("ًا") or w.endswith(("ي", "ىٰ")):
        long = bare(w)[-2:]
        return {"خا": "a", "با": "a"}.get(long, "") if form["suffix"] else ""
    w = re.sub("ً[اى]$", "ً", w).replace("ّ", "")
    return {"ُ": "u", "ٌ": "u", "َ": "a", "ً": "a", "ِ": "i", "ٍ": "i"}.get(w[-1:], "")


def analyse(stories: list[dict]) -> tuple[dict[str, list[dict]], list[str], list[str]]:
    source = read_source()
    lexicon: dict[str, list[str]] = {}
    skeleton: dict[str, list[list[str]]] = {}
    result: dict[str, list[dict]] = {}
    problems: list[str] = []
    notes: list[str] = []
    for story in stories:
        for scene in story["scenes"]:
            key = f"{story['number']}.{scene['index'] + 1}"
            words = scene["ar"].split()
            entries = source.get(key)
            if not entries:
                problems.append(f"{key}: fehlt")
                continue
            if entries[0][0] == "=":
                result[key] = result[entries[0][1]]
                if [w["ar"] for w in result[key]] != words:
                    problems.append(f"{key}: anderer Satz als {entries[0][1]}")
                continue
            if len(entries) != len(words):
                problems.append(f"{key}: {len(entries)} Einträge, {len(words)} Wörter")
                continue
            rows = []
            for word, e in zip(words, entries):
                exact, short = PUNCT.sub("", word), bare(word)
                role = e[-1] if len(e) in (2, 4) else ""
                if len(e) == 2 and not e[0]:
                    known = lexicon.get(exact)
                    if not known:
                        options = skeleton.get(short, [])
                        if len(options) != 1:
                            problems.append(f"{key}: {word} nicht eindeutig bekannt {options}")
                            continue
                        known = options[0]
                        notes.append(f"{key} {word} = {known[0]} ;{role}")
                    de, root, form = known
                elif len(e) in (3, 4):
                    de, root, form = e[:3]
                    lexicon.setdefault(exact, [de, root, form])
                    if [de, root, form] not in skeleton.setdefault(short, []):
                        skeleton[short].append([de, root, form])
                else:
                    problems.append(f"{key}: {word} {e}")
                    continue
                role, _, back = role.partition("-")
                if role and role not in ROLES:
                    problems.append(f"{key}: {word} Rolle {role}")
                    role = ""
                rows.append({"ar": word, "de": de, "root": root, "form": parse_form(form), "role": role, "back": int(back or 0)})
            check_cases(key, rows, problems)
            result[key] = [card(rows, i) for i in range(len(rows))]
    return result, problems, notes


def target(rows: list[dict], i: int) -> int:
    if rows[i]["back"]:
        return i - rows[i]["back"]
    j = i - 1
    while j > 0 and rows[j]["role"] == "a":
        j -= 1
    return j


def expected(rows: list[dict], i: int) -> str:
    r = rows[i]
    if any(p in "blk" for p in r["form"]["prefixes"]) and r["form"]["nominal"]:
        return "i"
    case = ROLES[r["role"]][2] if r["role"] else ""
    if case == "=":
        if r["role"] == "co":
            # the nearest earlier noun that is no attribute decides, or one further back with the same case
            seen = [expected(rows, j) for j in range(i) if rows[j]["form"]["nominal"]]
            own = ending(r["ar"], r["form"])
            both = [s for s in seen if s and s in own.split("/")]
            return both[-1] if both else "".join(seen[-1:])
        return expected(rows, target(rows, i)) if i else ""
    return case


def check_cases(key: str, rows: list[dict], problems: list[str]) -> None:
    for i, r in enumerate(rows):
        if not r["form"]["nominal"]:
            continue
        want, seen = expected(rows, i), ending(r["ar"], r["form"])
        if r["form"]["base"] == "num" and bare(r["ar"]).endswith(("مائة", "عشر")):
            continue  # compound numbers carry the case inside
        if not r["role"] and want == "":
            problems.append(f"{key}: {r['ar']} ({r['de']}) ohne Aufgabe")
        elif want and seen and want not in seen.split("/"):
            if want == "i" and seen == "a" and not r["ar"].endswith("ًا"):  # words without genitive ending
                bare_word = bare(r["ar"])
                if r["form"]["base"] == "e" or not re.match("[وفبلك]?ال", bare_word) and "ً" not in r["ar"]:
                    r["diptote"] = True
                    continue
            problems.append(f"{key}: {r['ar']} ({r['de']}) {r['role']} erwartet {want}, Endung {seen}")


def card(rows: list[dict], i: int) -> dict:
    r = rows[i]
    f = r["form"]
    word = PUNCT.sub("", r["ar"])
    if f["verb"]:
        name, term = TENSES[f["tense"]]
        pos = f"Verb, {name}" + (", Passiv" if f["passive"] else "") + f", {PERSONS[f['person']]}"
    elif f["nominal"]:
        name, term = NOMINAL[f["base"]]
        pos = name + NUMBER[f["number"]]
    else:
        pos, term = OTHER[f["kind"]]
    parts = [f"{PREFIXES[p][0]} {PREFIXES[p][1]}" for p in f["prefixes"]]
    if f["suffix"]:
        table = OWNER if f["nominal"] else OBJECT
        parts.append(f"angehängt {SUFFIX_AR[f['suffix']]} {table[f['suffix']]}")
    role, role_ar, why = "", "", ""
    if r["role"]:
        role, role_ar, _, why = ROLES[r["role"]]
        verbs = [j for j in range(i) if rows[j]["form"]["verb"]]
        why = why.format(
            v=PUNCT.sub("", rows[verbs[-1]]["ar"]) if verbs else "davor",
            prev=PUNCT.sub("", rows[i - 1]["ar"]) if i else "",
            t=PUNCT.sub("", rows[target(rows, i)]["ar"]) if i else "",
        )
    elif f["nominal"] and f["prefixes"]:
        role, role_ar, why = "Nach einer angehängten Präposition", "اِسْمٌ مَجْرُورٌ", "Präpositionen verlangen den Genitiv."
    if f["nominal"]:
        case = expected(rows, i) or ending(r["ar"], f)
        if case in CASES:
            shown = ending(r["ar"], f)
            why += f" Fall: {CASES[case][0]} ({CASES[case][1]})"
            why += ", an der Endung nicht zu hören." if not shown else (
                ", hier mit -a statt -i, weil das Wort nur zwei Endungen kennt." if r.get("diptote") else ".")
    return {
        "ar": r["ar"], "clean": bare(r["ar"]), "de": r["de"], "latin": romanize(word),
        "root": "-".join(r["root"]) or "—", "pos": pos, "pos_ar": term,
        "parts_de": " · ".join(parts), "role": role, "role_ar": role_ar, "role_de": why.strip(),
    }


def fix_spelling(stories: list[dict]) -> dict[str, str]:
    """Correct the sentences; returns old text -> new text so that recordings can follow."""
    moved = {}
    for story in stories:
        for scene in story["scenes"]:
            old = scene["ar"]
            for a, b in SPELLING:
                scene["ar"] = scene["ar"].replace(a, b)
            if scene["ar"] != old:
                moved[old] = scene["ar"]
    return moved


def move_audio(moved: dict[str, str]) -> None:
    from qt_app.audio_engine import bundled_audio_key

    folder = ROOT / "static" / "media" / "audio" / "bundled"
    path = ROOT / "app" / "data" / "audio_timings.json"
    timings = json.loads(path.read_text(encoding="utf-8"))
    for old, new in moved.items():
        a, b = bundled_audio_key(old), bundled_audio_key(new)
        for file in folder.glob(f"ar_{a}.*"):
            file.rename(file.with_name(f"ar_{b}{file.suffix}"))
        if a in timings:
            timings[b] = timings.pop(a)
    path.write_text(json.dumps(timings, separators=(",", ":")), encoding="utf-8")


def main() -> int:
    data = json.loads(STORIES.read_text(encoding="utf-8"))
    moved = fix_spelling(data["stories"])
    cards, problems, notes = analyse(data["stories"])
    if "--notes" in sys.argv:
        print("\n".join(notes))
    if problems:
        print("\n".join(problems))
        return 1
    print(f"{sum(map(len, cards.values()))} Wörter geprüft")
    if "--check" in sys.argv:
        return 0
    for story in data["stories"]:
        for scene in story["scenes"]:
            scene["words"] = cards[f"{story['number']}.{scene['index'] + 1}"]
            scene["latin"] = phrase_latin(scene["ar"])
            for old in ("discovery_word", "discovery_root", "discovery_scholar"):
                scene.pop(old, None)
    data["version"] = "13.1.0"
    STORIES.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    move_audio(moved)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
