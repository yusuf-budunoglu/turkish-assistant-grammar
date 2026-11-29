"""Turkish noun inflection for the case suffixes a voice assistant needs.

Covers vowel harmony (two-way and four-way), consonant assimilation of the
D- suffixes after voiceless consonants, buffer consonants after vowels,
final-consonant softening before vowel-initial suffixes, apostrophes on
proper nouns, and loanwords with front harmony after a back vowel
(e.g. "saat" -> "saate", "saatte").
"""
from __future__ import annotations

BACK = set("aıou")
FRONT = set("eiöü")
ROUNDED = set("oöuü")
VOWELS = BACK | FRONT | set("âîû")
VOICELESS = set("fstkçşhp")  # "fıstıkçı şahap"
SOFTEN = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}

CASES = ("nom", "acc", "dat", "loc", "abl", "gen")


def tr_lower(s: str) -> str:
    """Lowercase with Turkish dotted/dotless i."""
    return s.replace("I", "ı").replace("İ", "i").lower()


def last_vowel(word: str) -> str:
    for ch in reversed(tr_lower(word)):
        if ch in VOWELS:
            return {"â": "a", "î": "i", "û": "u"}.get(ch, ch)
    raise ValueError(f"no vowel in {word!r}")


def harmony_a(v: str) -> str:
    """Two-way harmony: -A is 'a' after back vowels, 'e' after front."""
    return "a" if v in BACK else "e"


def harmony_i(v: str) -> str:
    """Four-way harmony: -I is ı/i/u/ü by backness and rounding."""
    if v in BACK:
        return "u" if v in ROUNDED else "ı"
    return "ü" if v in ROUNDED else "i"


def inflect(word: str, case: str, *, proper: bool = False,
            soften: bool = False, front: bool = False) -> str:
    """Inflect the last word of `word` for `case`.

    proper: write the suffix after an apostrophe and never soften (Turkish
            spelling keeps proper names intact: "Mehmet'e", "Burak'ı").
    soften: final p/ç/t/k turns into b/c/d/ğ before a vowel-initial suffix
            ("dört" -> "dörde", "buçuk" -> "buçuğa").
    front:  loanword that takes front-vowel suffixes despite a back last
            vowel ("saat" -> "saate").
    """
    if case == "nom":
        return word
    if case not in CASES:
        raise ValueError(case)
    head, _, last = word.rpartition(" ")
    low = tr_lower(last)
    v = last_vowel(low)
    if front:
        v = "i" if v in "aı" else "ü"
    ends_vowel = low[-1] in VOWELS
    final = low[-1]

    if case in ("loc", "abl"):
        d = "t" if final in VOICELESS else "d"
        suffix = d + harmony_a(v) + ("n" if case == "abl" else "")
        stem = last
    else:  # acc / dat / gen start with a vowel
        vowel = harmony_a(v) if case == "dat" else harmony_i(v)
        tail = "n" if case == "gen" else ""
        if ends_vowel:
            buffer = "n" if case == "gen" else "y"
            suffix, stem = buffer + vowel + tail, last
        else:
            suffix, stem = vowel + tail, last
            if soften and not proper and final in SOFTEN:
                repl = SOFTEN[final]
                if final == "k" and len(low) > 1 and low[-2] == "n":
                    repl = "g"  # renk -> rengi
                stem = last[:-1] + repl
    out = stem + ("'" if proper else "") + suffix
    return (head + " " + out) if head else out


# ---- verbs ---------------------------------------------------------------

# monosyllabic stems that take -Ir in the aorist instead of -Ar
AORIST_IR = {"al", "bil", "bul", "dur", "gel", "gör", "kal", "ol", "öl", "san", "var", "ver", "vur"}
# stems whose final t softens to d before a vowel ("et" -> "eder", "edebilir")
SOFT_VERBS = {"et", "git", "tat", "güt"}


def _syllables(word: str) -> int:
    return sum(ch in VOWELS for ch in tr_lower(word))


def _vowel_stem(stem: str) -> str:
    """Stem as it appears before a vowel-initial suffix."""
    return stem[:-1] + "d" if stem in SOFT_VERBS else stem


def aorist(verb: str) -> str:
    """Third-person aorist: kur -> kurar, gönder -> gönderir, et -> eder."""
    head, _, stem = verb.rpartition(" ")
    low = tr_lower(stem)
    v = last_vowel(low)
    if low[-1] in VOWELS:
        form = stem + "r"
    elif _syllables(low) == 1 and low not in AORIST_IR:
        form = _vowel_stem(stem) + harmony_a(v) + "r"
    else:
        form = _vowel_stem(stem) + harmony_i(v) + "r"
    return (head + " " + form) if head else form


def question_2sg(form: str) -> str:
    """Add the 2nd-person question particle: 'kurar' -> 'kurar mısın'."""
    i = harmony_i(last_vowel(form))
    return f"{form} m{i}s{i}n"


def abilitative(verb: str) -> str:
    """Ability + aorist: kur -> kurabilir, ara -> arayabilir, et -> edebilir."""
    head, _, stem = verb.rpartition(" ")
    low = tr_lower(stem)
    buffer = "y" if low[-1] in VOWELS else ""
    form = _vowel_stem(stem) + buffer + harmony_a(last_vowel(low)) + "bilir"
    return (head + " " + form) if head else form


def request_forms(verb: str) -> list[str]:
    """Ways to ask a device to do `verb`: imperative, aorist question,
    ability question. 'kur' -> ['kur', 'kurar mısın', 'kurabilir misin']."""
    return [verb, question_2sg(aorist(verb)), question_2sg(abilitative(verb))]


def with_ki(word: str) -> str:
    """Adjective-forming -ki: yarın -> yarınki, bugün -> bugünkü (exception)."""
    low = tr_lower(word)
    return word + ("kü" if low in {"bugün", "dün"} else "ki")
