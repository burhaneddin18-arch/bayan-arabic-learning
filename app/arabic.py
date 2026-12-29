"""Pronunciation of vocalised Arabic in Latin letters, split into syllables."""

from __future__ import annotations

import re

CONSONANTS = {
    "ب": "b", "ت": "t", "ث": "th", "ج": "dsch", "ح": "ḥ", "خ": "ch", "د": "d", "ذ": "dh", "ر": "r", "ز": "z",
    "س": "s", "ش": "sch", "ص": "ṣ", "ض": "ḍ", "ط": "ṭ", "ظ": "ẓ", "ع": "ʿ", "غ": "gh", "ف": "f", "ق": "q",
    "ك": "k", "ل": "l", "م": "m", "ن": "n", "ه": "h", "ة": "t", "و": "w", "ي": "y",
    "ء": "ʾ", "أ": "ʾ", "إ": "ʾ", "ؤ": "ʾ", "ئ": "ʾ",
}
VOWELS = {"َ": "a", "ُ": "u", "ِ": "i", "ً": "an", "ٌ": "un", "ٍ": "in", "ٰ": "ā"}
SUN = set("تثدذرزسشصضطظلن")
SHADDA, SUKUN, DAGGER = "ّ", "ْ", "ٰ"
PREFIXES = (("وَ", "wa"), ("فَ", "fa"), ("بِ", "bi"), ("لِ", "li"), ("كَ", "ka"))
_MARKS = "ًٌٍَُِّْٰ"
_PUNCT = re.compile(r"[^\u0621-\u0652\u0670\u0671\u0649]")


def _units(word: str) -> list[tuple[str, str]]:
    units: list[tuple[str, str]] = []
    for ch in word:
        if ch in _MARKS and units:
            units[-1] = (units[-1][0], units[-1][1] + ch)
        elif ch not in _MARKS:
            units.append((ch, ""))
    return units


def sounds(word: str) -> list[str]:
    """Consonants and vowels in order; a vowel is any entry starting with a vowel letter."""
    word = _PUNCT.sub("", word).replace("ـ", "")
    units = _units(word)
    out: list[str] = []
    first = 0
    # Article: assimilated before sun letters. A prefix may stand in front of it.
    k = 0
    while k < 2 and k < len(units) and units[k][0] in "وفبك" and units[k][1] in ("َ", "ِ") and _is_article(units, k + 1):
        out += [CONSONANTS[units[k][0]], VOWELS[units[k][1]]]
        k += 1
        break
    if _is_article(units, k):
        nxt = units[k + 2][0]
        if not out:
            out.append("a")
        if nxt == "ل" and SHADDA not in units[k + 2][1] and "ا" == units[k][0]:
            out.append("l")
        elif nxt not in SUN:
            out.append("l")
        first = k + 2
    elif k:
        out, first = [], 0
    for i in range(first, len(units)):
        ch, marks = units[i]
        after = units[i + 1] if i + 1 < len(units) else None
        last = out[-1] if out else ""
        vowel = next((VOWELS[m] for m in marks if m in VOWELS and m != DAGGER), "")
        if DAGGER in marks and ch not in "ىا":
            vowel = "ā"
        silent_l = after and SHADDA in after[1] and (after[0] == "ل" or i == 1 and units[0] == ("ل", "ِ") and after[0] in SUN)
        if ch == "ل" and not marks and silent_l:
            continue
        if ch == "آ":
            out += ["ʾ", "ā"]
        elif ch in "اٱى":
            if vowel:
                if not last or not is_vowel(last):  # silent after a vowel
                    out.append(vowel)
            elif i == 1 and is_vowel(last) and units[0][0] in "وفبكل" and after and SUKUN in after[1]:
                continue
            elif last in ("a", "ā"):
                out[-1] = "ā"
            elif not out:
                out.append("a" if after and after[0] == "ل" else "i")
        elif ch == "و" and not vowel and SHADDA not in marks and last == "u":
            out[-1] = "ū"
        elif ch == "ي" and not vowel and SHADDA not in marks and last == "i":
            out[-1] = "ī"
        else:
            sound = CONSONANTS.get(ch)
            if not sound:
                continue
            out.append(sound)
            if SHADDA in marks:
                out.append(sound)
            if vowel in ("an", "un", "in"):
                out += [vowel[0], "n"]
                if after and after[0] in "اى":
                    break
            elif vowel:
                out.append(vowel)
    for i in range(1, len(out)):
        glide = {"y": "ai", "w": "au"}.get(out[i])  # diphthongs as in bait and yaum
        after = out[i + 1] if i + 1 < len(out) else ""
        if glide and out[i - 1] == "a" and after != out[i] and not (after and is_vowel(after)):
            out[i - 1:i + 1] = [glide, ""]
    out = [s for s in out if s]
    if len(out) > 1 and out[0] == "ʾ":
        out = out[1:]
    return out


def _is_article(units: list[tuple[str, str]], k: int) -> bool:
    return (
        len(units) > k + 2
        and units[k][0] == "ا"
        and units[k][1] == ""
        and units[k + 1][0] == "ل"
        and (units[k + 1][1] in ("", SUKUN))
        and (SHADDA in units[k + 2][1] or units[k + 2][0] not in SUN)
        and bool(units[k + 2][1] or units[k + 2][0] in "اإأآ")
    )


def is_vowel(sound: str) -> bool:
    return bool(sound) and sound[0] in "aiuāīū"


def syllables(word: str) -> list[str]:
    """Split into open and closed syllables, for reading slowly: كَرَّمَهُ gives kar, ra, ma, hu."""
    snd = sounds(word)
    vowels = [i for i, s in enumerate(snd) if is_vowel(s)]
    if not vowels:
        return ["".join(snd)] if snd else []
    cuts = [0]
    for a, b in zip(vowels, vowels[1:]):
        cuts.append(b if b == a + 1 else b - 1)
    cuts.append(len(snd))
    return ["".join(snd[a:b]) for a, b in zip(cuts, cuts[1:])]


def romanize(word: str) -> str:
    return "".join(sounds(word))


def phrase_latin(text: str) -> str:
    """Several words as they are read together: the first vowel of the article is dropped after a vowel."""
    out = ""
    for w in text.split():
        r = romanize(w)
        if out and is_vowel(out[-1]) and re.match(r"\W*(ا|اِ|اُ|ٱ)", w) and r[:1] in tuple("aiu"):
            r = r[1:]
        out += (" " if out else "") + r
        if re.search(r"[:.،؟]$", w):
            out += w[-1].replace("،", ",").replace("؟", "?")
    return out[:1].upper() + out[1:]
