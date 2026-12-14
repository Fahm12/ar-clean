"""ar-clean: read Arabic-language spreadsheet data the way a human reads it."""
from .dates import parse_date
from .digits import has_arabic_digits, strip_grouping, to_ascii_digits
from .numbers import parse_number
from .text import normalize

__version__ = "0.1.0"
__all__ = [
    "has_arabic_digits",
    "normalize",
    "parse_date",
    "parse_number",
    "strip_grouping",
    "to_ascii_digits",
]
