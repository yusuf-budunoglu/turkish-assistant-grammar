"""Fill placeholders in Turkish UI strings with the right suffix.

A translated string like "{name}'e mesaj gönder" is wrong for half of all
names: the suffix depends on the vowels and last sound of the inserted value
(Ayşe'ye, Burak'a, Kars'a, Ömür'e). This module lets a template ask for a case
instead of hard-coding one:

    fill("{name:dat} mesaj gönder", name="Burak")      -> "Burak'a mesaj gönder"
    fill("Size {name:q} yardımcı oldu?", name="Onur")  -> "Size Onur mu yardımcı oldu?"
    fill("Alarm {n:loc} çalacak", n=4)                  -> "Alarm 4'te çalacak"

Supported markers after the colon: nom, acc, dat, loc, abl, gen, and q
(the question particle mI, written as a separate word). Numbers are inflected
by how they are read aloud (4 -> dört -> 4'te), which is what Turkish spelling
follows.
"""
from __future__ import annotations

import re

from .morph import CASES, harmony_i, inflect, last_vowel
from .normalize import number_words

_PLACEHOLDER = re.compile(r"\{(\w+)(?::(\w+))?\}")


def spoken(value: str) -> str:
    """The form a reader says aloud, which decides the suffix."""
    if value.isdigit():
        return number_words(int(value))
    return value


def attach(value, marker: str | None) -> str:
    text = str(value)
    if not marker or marker == "nom":
        return text
    said = spoken(text)
    if marker == "q":
        return f"{text} m{harmony_i(last_vowel(said))}"
    if marker not in CASES:
        raise ValueError(f"unknown marker {marker!r}")
    suffix = inflect(said, marker, proper=True).rsplit("'", 1)[1]
    return f"{text}'{suffix}"


def fill(template: str, **values) -> str:
    def sub(m: re.Match) -> str:
        key, marker = m.group(1), m.group(2)
        if key not in values:
            raise KeyError(key)
        return attach(values[key], marker)
    return _PLACEHOLDER.sub(sub, template)
