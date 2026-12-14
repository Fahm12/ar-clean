"""Arabic-Indic digits and separators -> ASCII.

Egyptian POS systems, bank exports and Excel sheets written on an Arabic
keyboard often carry digits from the Arabic-Indic block (U+0660..U+0669) or
the extended block used in Persian/Urdu (U+06F0..U+06F9). Python's ``float()``
and ``datetime`` cannot read either of them, so a column that looks numeric to
a human arrives as text in the pipeline.
"""
from __future__ import annotations

ARABIC_INDIC = "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"
EXTENDED_ARABIC_INDIC = "\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9"
ASCII_DIGITS = "0123456789"

ARABIC_DECIMAL_SEPARATOR = "\u066b"   # ٫
ARABIC_THOUSANDS_SEPARATOR = "\u066c"  # ٬
ARABIC_PERCENT = "\u066a"             # ٪

_MAP = {}
for _src in (ARABIC_INDIC, EXTENDED_ARABIC_INDIC):
    _MAP.update(dict(zip(_src, ASCII_DIGITS)))
_MAP.update({
    ARABIC_DECIMAL_SEPARATOR: ".",
    ARABIC_THOUSANDS_SEPARATOR: ",",
    ARABIC_PERCENT: "%",
})

TRANSLATION = str.maketrans(_MAP)

_GROUPING = {",", ARABIC_THOUSANDS_SEPARATOR, "\u00a0", " ", "\u2009", "'"}


def to_ascii_digits(text: str) -> str:
    """Return ``text`` with Arabic-Indic digits and separators mapped to ASCII."""
    if not isinstance(text, str):
        raise TypeError("to_ascii_digits() expects a str")
    return text.translate(TRANSLATION)


def has_arabic_digits(text: str) -> bool:
    """True when ``text`` contains at least one Arabic-Indic digit."""
    return any(ch in ARABIC_INDIC or ch in EXTENDED_ARABIC_INDIC for ch in text)


def strip_grouping(text: str) -> str:
    """Remove thousands separators (ASCII and Arabic) and stray spaces."""
    return "".join(ch for ch in text if ch not in _GROUPING)
