"""Text normalization so typed or LLM-written commands can be compared with
grammar output the way a speech recognizer would produce it: lowercase with
Turkish i/ı, no punctuation or apostrophes, numbers written as words with
their case suffix attached ("7'de" -> "yedide", "4'e" -> "dörde").
"""
from __future__ import annotations

import re

from .morph import SOFTEN, tr_lower

ONES = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
TENS = ["", "on", "yirmi", "otuz", "kırk", "elli"]
SOFTENING_NUMBERS = {"dört"}  # the only numeral that softens: dört -> dördü, dörde


def number_words(n: int) -> str:
    if not 0 <= n < 60:
        raise ValueError(n)
    if n == 0:
        return "sıfır"
    return " ".join(w for w in (TENS[n // 10], ONES[n % 10]) if w)


def _num_with_suffix(m: re.Match) -> str:
    words = number_words(int(m.group(1)))
    suffix = tr_lower(m.group(2) or "")
    if suffix and suffix[0] in "aeıioöuü":
        last = words.split()[-1]
        if last in SOFTENING_NUMBERS:
            words = words[: -1] + SOFTEN[words[-1]]
    return words + suffix


def _half_past(m: re.Match) -> str:
    suffix = tr_lower(m.group(2) or "")
    half = "buçuğ" if suffix[:1] in tuple("aeıioöuü") and suffix else "buçuk"
    return f"{number_words(int(m.group(1)))} {half}{suffix}"


def normalize(text: str) -> str:
    t = tr_lower(text)
    t = re.sub(r"\b(\d{1,2})[:.]30(?:['’]?([a-zçğıöşü]+))?\b", _half_past, t)  # 7:30'a -> yedi buçuğa
    t = re.sub(r"\b(\d{1,2})(?:['’]?([a-zçğıöşü]+))?\b", _num_with_suffix, t)
    t = re.sub(r"['’`]", "", t)
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()
