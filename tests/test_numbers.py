import unittest
from decimal import Decimal

from ar_clean.numbers import parse_number


class TestParseNumber(unittest.TestCase):
    def test_plain_integer(self):
        self.assertEqual(parse_number("1234"), Decimal("1234"))

    def test_arabic_indic_digits(self):
        self.assertEqual(parse_number("\u0661\u0662\u0663\u0664"), Decimal("1234"))

    def test_arabic_decimal_separator(self):
        self.assertEqual(parse_number("\u0661\u0662\u0663\u0664\u066b\u0665"), Decimal("1234.5"))

    def test_ascii_thousands_separator(self):
        self.assertEqual(parse_number("1,234.50"), Decimal("1234.50"))

    def test_arabic_thousands_separator(self):
        self.assertEqual(parse_number("\u0661\u066c\u0662\u0663\u0664"), Decimal("1234"))

    def test_accounting_parentheses_negative(self):
        self.assertEqual(parse_number("(1,200)"), Decimal("-1200"))

    def test_leading_minus(self):
        self.assertEqual(parse_number("-42"), Decimal("-42"))

    def test_currency_suffix_arabic(self):
        self.assertEqual(parse_number("1500 ج.م"), Decimal("1500"))

    def test_currency_suffix_egp(self):
        self.assertEqual(parse_number("1500 EGP"), Decimal("1500"))

    def test_percent_refused_by_default(self):
        self.assertIsNone(parse_number("15%"))

    def test_percent_allowed_when_asked(self):
        self.assertEqual(parse_number("15%", allow_percent=True), Decimal("15"))

    def test_bidi_marks_are_ignored(self):
        self.assertEqual(parse_number("\u200f1200\u200e"), Decimal("1200"))

    def test_empty_and_none(self):
        self.assertIsNone(parse_number(""))
        self.assertIsNone(parse_number("   "))
        self.assertIsNone(parse_number(None))

    def test_garbage(self):
        self.assertIsNone(parse_number("n/a"))
        self.assertIsNone(parse_number("--"))

    def test_float_input_keeps_exact_repr(self):
        self.assertEqual(parse_number(0.1), Decimal("0.1"))

    def test_bool_is_not_a_number(self):
        self.assertIsNone(parse_number(True))

    def test_no_float_rounding_on_sum(self):
        total = sum(parse_number(x) for x in ["0.1", "0.2"])
        self.assertEqual(total, Decimal("0.3"))


if __name__ == "__main__":
    unittest.main()
