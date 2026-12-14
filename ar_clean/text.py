"""Normalisation for Arabic text coming out of spreadsheets and web pages.

The rules here are the ones that matter for matching and for search: drop the
marks that carry no meaning for a computer (harakat, tatweel, bidi controls),
and fold the letter variants that Arabic keyboards produce for the same sound
(أ إ آ ٱ -> ا, ى -> ي, ة -> ه) so that "فاتورة" and "فاتوره" compare equal.
"""
from __future__ import annotations

import re

TASHKEEL_RANGES = "\u064b-\u0652\u0653-\u0655\u0670\u06d6-\u06ed"
TATWEEL = "\u0640"
BIDI_CONTROLS = "\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069"

_TASHKEEL_RE = re.compile("[" + TASHKEEL_RANGES + "]+")
_TATWEEL_RE = re.compile(TATWEEL)
_BIDI_RE = re.compile("[" + BIDI_CONTROLS + "]")
_SPACE_RE = re.compile(r"[ \t\u00a0\u2007\u202f]+")

# Folded letter variants. Keeping this as data (not code) makes the choice
# visible and testable.
LETTER_FOLD = {
    "\u0623": "\u0627",  # أ -> ا
    "\u0625": "\u0627",  # إ -> ا
    "\u0622": "\u0627",  # آ -> ا
    "\u0671": "\u0627",  # ٱ -> ا
    "\u0649": "\u064a",  # ى -> ي
    "\u0626": "\u064a",  # ئ -> ي
    "\u0624": "\u0648",  # ؤ -> و
}
TA_MARBUTA_FOLD = {"\u0629": "\u0647"}  # ة -> ه

_ARABIC_LETTER_RE = re.compile("[\u0621-\u064a\u066e-\u06d3]")


def strip_tashkeel(text: str) -> str:
    """Remove harakat, shadda, sukun, superscript alef and Quranic marks."""
    return _TASHKEEL_RE.sub("", text)


def strip_tatweel(text: str) -> str:
    """Remove the kashida (tatweel) padding character."""
    return _TATWEEL_RE.sub("", text)


def remove_bidi_controls(text: str) -> str:
    """Remove LRM/RLM/ALM and the embedding/isolate controls."""
    return _BIDI_RE.sub("", text)


def unify_letters(text: str, *, ta_marbuta: bool = True) -> str:
    """Fold alef/ya/waw variants; optionally fold ta marbuta to ha."""
    table = dict(LETTER_FOLD)
    if ta_marbuta:
        table.update(TA_MARBUTA_FOLD)
    return text.translate(str.maketrans(table))


def collapse_whitespace(text: str) -> str:
    """Collapse runs of spaces (including non-breaking ones) and strip."""
    return _SPACE_RE.sub(" ", text).strip()


def normalize(
    text: str,
    *,
    tashkeel: bool = True,
    tatweel: bool = True,
    bidi: bool = True,
    letters: bool = True,
    ta_marbuta: bool = True,
    whitespace: bool = True,
) -> str:
    """Apply the cleaning steps in a fixed, idempotent order."""
    if not isinstance(text, str):
        raise TypeError("normalize() expects a str")
    out = text
    if bidi:
        out = remove_bidi_controls(out)
    if tashkeel:
        out = strip_tashkeel(out)
    if tatweel:
        out = strip_tatweel(out)
    if letters:
        out = unify_letters(out, ta_marbuta=ta_marbuta)
    if whitespace:
        out = collapse_whitespace(out)
    return out


def arabic_ratio(text: str) -> float:
    """Share of letters in ``text`` that are Arabic script (0.0 .. 1.0)."""
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return 0.0
    arabic = sum(1 for ch in letters if _ARABIC_LETTER_RE.match(ch))
    return arabic / len(letters)
