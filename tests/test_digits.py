import unittest

from ar_clean.digits import (
    ARABIC_INDIC,
    EXTENDED_ARABIC_INDIC,
    has_arabic_digits,
    strip_grouping,
    to_ascii_digits,
)


class TestToAsciiDigits(unittest.TestCase):
    def test_maps_every_arabic_indic_digit(self):
        self.assertEqual(to_ascii_digits(ARABIC_INDIC), "0123456789")

    def test_maps_every_extended_digit(self):
        self.assertEqual(to_ascii_digits(EXTENDED_ARABIC_INDIC), "0123456789")

    def test_maps_arabic_decimal_separator(self):
        self.assertEqual(to_ascii_digits("\u0661\u0662\u066b\u0665"), "12.5")

    def test_maps_arabic_thousands_separator(self):
        self.assertEqual(to_ascii_digits("\u0661\u066c\u0662\u0663\u0664"), "1,234")

    def test_leaves_ascii_and_arabic_letters_alone(self):
        self.assertEqual(to_ascii_digits("فاتورة 12 EGP"), "فاتورة 12 EGP")

    def test_empty_string(self):
        self.assertEqual(to_ascii_digits(""), "")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            to_ascii_digits(12)

    def test_is_idempotent(self):
        once = to_ascii_digits("\u0661\u0662\u0663")
        self.assertEqual(to_ascii_digits(once), once)


class TestHasArabicDigits(unittest.TestCase):
    def test_detects_arabic_indic(self):
        self.assertTrue(has_arabic_digits("رقم \u0661\u0662"))

    def test_detects_extended(self):
        self.assertTrue(has_arabic_digits("\u06f1\u06f2"))

    def test_false_for_ascii_only(self):
        self.assertFalse(has_arabic_digits("invoice 2026"))


class TestStripGrouping(unittest.TestCase):
    def test_removes_ascii_and_arabic_separators(self):
        self.assertEqual(strip_grouping("1,234,567"), "1234567")
        self.assertEqual(strip_grouping("\u0661\u066c\u0662\u0663\u0664"), "\u0661\u0662\u0663\u0664")

    def test_removes_spaces_used_as_grouping(self):
        self.assertEqual(strip_grouping("1 234 567"), "1234567")


if __name__ == "__main__":
    unittest.main()
