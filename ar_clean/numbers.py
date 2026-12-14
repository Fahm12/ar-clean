"""Parse money and quantity cells the way an Egyptian sheet actually writes them.

Handles Arabic-Indic digits, the Arabic decimal separator (٫), Arabic and ASCII
thousands separators, accounting negatives in parentheses, currency words
("ج.م", "جنيه", "EGP") and an optional percent sign. Returns ``Decimal`` so
sums of parsed amounts stay exact, or ``None`` when the cell cannot be read.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation

from .digits import strip_grouping, to_ascii_digits
from .text import remove_bidi_controls

CURRENCY_TOKENS = (
    "ج.م.", "ج.م", "جم", "جنيه", "ريال", "ر.س", "درهم", "دينار",
    "egp", "sar", "aed", "usd", "eur", "$", "\u20ac", "\u00a3",
)
PERCENT_TOKENS = ("%", "\u066a")


def parse_number(value, *, allow_percent: bool = False):
    """Return a ``Decimal`` for a messy numeric cell, or ``None``."""
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float, Decimal)):
        return Decimal(str(value))

    text = remove_bidi_controls(str(value)).strip()
    if not text:
        return None
    text = to_ascii_digits(text).strip()

    negative = False
    if text.startswith("(") and text.endswith(")"):
        negative = True
        text = text[1:-1].strip()

    lowered = text.lower()
    for token in CURRENCY_TOKENS:
        if lowered.endswith(token):
            text = text[: -len(token)].strip()
            lowered = text.lower()

    percent = False
    for token in PERCENT_TOKENS:
        if text.endswith(token):
            percent = True
            text = text[: -len(token)].strip()
            break
    if percent and not allow_percent:
        return None

    text = text.replace(" ", "")
    if text.startswith("-"):
        negative = not negative
        text = text[1:]
    elif text.startswith("+"):
        text = text[1:]

    text = strip_grouping(text)
    if not text:
        return None

    try:
        number = Decimal(text)
    except (InvalidOperation, ValueError):
        return None
    return -number if negative else number
