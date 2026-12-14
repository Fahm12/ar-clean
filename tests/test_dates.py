import unittest
from datetime import date

from ar_clean.dates import parse_date


class TestParseDate(unittest.TestCase):
    def test_day_first_arabic_digits(self):
        self.assertEqual(parse_date("\u0661\u0664/\u0661\u0662/\u0662\u0660\u0662\u0666"), date(2026, 12, 14))

    def test_day_first_ascii(self):
        self.assertEqual(parse_date("14/12/2026"), date(2026, 12, 14))

    def test_iso_wins_regardless_of_dayfirst(self):
        self.assertEqual(parse_date("2026-12-14"), date(2026, 12, 14))

    def test_month_first_when_asked(self):
        self.assertEqual(parse_date("12/14/2026", dayfirst=False), date(2026, 12, 14))

    def test_dots_as_separators(self):
        self.assertEqual(parse_date("14.12.2026"), date(2026, 12, 14))

    def test_two_digit_year(self):
        self.assertEqual(parse_date("14/12/26"), date(2026, 12, 14))

    def test_arabic_month_name(self):
        self.assertEqual(parse_date("14 ديسمبر 2026"), date(2026, 12, 14))

    def test_arabic_month_name_with_hamza(self):
        self.assertEqual(parse_date("3 أغسطس 2026"), date(2026, 8, 3))

    def test_english_month_name(self):
        self.assertEqual(parse_date("14 December 2026"), date(2026, 12, 14))

    def test_time_part_is_dropped(self):
        self.assertEqual(parse_date("14/12/2026 09:30"), date(2026, 12, 14))

    def test_impossible_date_returns_none(self):
        self.assertIsNone(parse_date("31/02/2026"))

    def test_empty_returns_none(self):
        self.assertIsNone(parse_date(""))
        self.assertIsNone(parse_date(None))

    def test_free_text_returns_none(self):
        self.assertIsNone(parse_date("الشهر القادم"))

    def test_date_passthrough(self):
        self.assertEqual(parse_date(date(2026, 1, 2)), date(2026, 1, 2))


if __name__ == "__main__":
    unittest.main()
