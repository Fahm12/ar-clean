"""Parse the date shapes that show up in Arabic-language exports."""
from __future__ import annotations

import re
from datetime import date

from .digits import to_ascii_digits
from .text import normalize

ARABIC_MONTHS = {
    "يناير": 1, "فبراير": 2, "مارس": 3, "ابريل": 4, "أبريل": 4, "مايو": 5,
    "يونيو": 6, "يوليو": 7, "اغسطس": 8, "أغسطس": 8, "سبتمبر": 9,
    "اكتوبر": 10, "أكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12,
}
ENGLISH_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
    "december": 12,
}
_SEPARATORS = re.compile(r"[/\-.]")
_TIME_TAIL_RE = re.compile(r"[ T]\d{1,2}:\d{2}(:\d{2})?$")


def _month_from_name(name: str):
    key = normalize(name).strip()
    if key in ARABIC_MONTHS:
        return ARABIC_MONTHS[key]
    return ENGLISH_MONTHS.get(key.lower())


def _year(raw: str) -> int:
    year = int(raw)
    if year < 100:
        year += 2000
    return year


def parse_date(value, *, dayfirst: bool = True):
    """Return a ``datetime.date`` for a messy date cell, or ``None``.

    ``dayfirst`` follows the Egyptian convention (dd/mm/yyyy). A leading
    four-digit field is always read as the year, so ISO input is unambiguous.
    """
    if value is None:
        return None
    if isinstance(value, date):
        return value

    text = normalize(to_ascii_digits(str(value))).strip()
    if not text:
        return None
    # Drop a trailing time part: "14/12/2026 09:30" or "14/12/2026T09:30:00".
    text = _TIME_TAIL_RE.sub("", text)

    parts = [p for p in _SEPARATORS.split(text) if p]
    if len(parts) == 3:
        if len(parts[0]) == 4:  # yyyy-mm-dd
            year, month, day = parts
        elif dayfirst:
            day, month, year = parts
        else:
            month, day, year = parts
        try:
            return date(_year(year), int(month), int(day))
        except ValueError:
            return None

    tokens = text.replace(",", " ").split()
    if len(tokens) == 3:
        try:
            if tokens[0].isdigit():          # 14 ديسمبر 2026
                day, month_name, year = tokens
            else:                             # ديسمبر 14 2026
                month_name, day, year = tokens
            month = _month_from_name(month_name)
            if month is None:
                return None
            return date(_year(year), month, int(day))
        except ValueError:
            return None
    return None
