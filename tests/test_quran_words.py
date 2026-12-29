import json

from app.arabic import romanize, syllables
from scripts.build_quran_analysis import STORIES, analyse

DATA = json.loads(STORIES.read_text(encoding="utf-8"))
WORDS = {f"{s['number']}.{c['index'] + 1}": c["words"] for s in DATA["stories"] for c in s["scenes"]}


def find(scene, start):
    return next(w for w in WORDS[scene] if w["clean"] == start)


def test_analysis_agrees_with_case_endings_and_data():
    cards, problems, _ = analyse(DATA["stories"])
    assert problems == []
    assert cards == WORDS  # the file was built from the current source


def test_every_word_is_explained():
    for words in WORDS.values():
        for w in words:
            if w["clean"].strip("—ﷺ"):
                assert w["de"] and w["latin"] and w["pos"], w
            assert "syntax_source" not in w


def test_former_mistakes():
    assert find("1.2", "ونفخ")["pos"].startswith("Verb")
    assert find("1.6", "فنسيا")["pos"] == "Verb, Vergangenheit, sie beide"
    assert find("1.6", "وأكلا")["pos"].startswith("Verb")
    assert find("1.3", "أمام")["pos"] == "Umstandswort"
    assert "Nominativ" in find("12.6", "العظيمة")["role_de"]


def test_pronunciation():
    for word, latin in {"وَالشَّمْسَ": "waschschamsa", "اللّٰهُ": "allāhu", "لِلنَّاظِرِينَ": "linnāẓirīna", "بَيْتِ": "baiti",
                        "قَوْمَهُ": "qaumahu", "فَاطْمَأَنَّتِ": "faṭmaʾannati", "أَيُّوبُ": "ayyūbu", "الاِبْنُ": "alibnu"}.items():
        assert romanize(word) == latin
    assert syllables("وَكَرَّمَهُ") == ["wa", "kar", "ra", "ma", "hu"]
