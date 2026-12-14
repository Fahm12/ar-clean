import unittest

from ar_clean.text import (
    arabic_ratio,
    collapse_whitespace,
    normalize,
    remove_bidi_controls,
    strip_tashkeel,
    strip_tatweel,
    unify_letters,
)


class TestStripTashkeel(unittest.TestCase):
    def test_removes_harakat(self):
        self.assertEqual(strip_tashkeel("\u0641\u064e\u0627\u062a\u064f\u0648\u0631\u064e\u0629"), "فاتورة")

    def test_removes_shadda_and_sukun(self):
        self.assertEqual(strip_tashkeel("\u0645\u064f\u062f\u0651"), "مد")

    def test_keeps_plain_letters(self):
        self.assertEqual(strip_tashkeel("فاتورة"), "فاتورة")


class TestStripTatweel(unittest.TestCase):
    def test_removes_kashida(self):
        self.assertEqual(strip_tatweel("\u0645\u0640\u0640\u0627\u0644"), "مال")


class TestRemoveBidi(unittest.TestCase):
    def test_removes_marks_and_embeddings(self):
        raw = "\u200f\u0627\u0644\u0645\u0628\u0644\u063a\u200e \u202b12\u202c"
        self.assertEqual(remove_bidi_controls(raw), "المبلغ 12")


class TestUnifyLetters(unittest.TestCase):
    def test_folds_alef_variants(self):
        self.assertEqual(unify_letters("أحمد إبراهيم آمن"), "احمد ابراهيم امن")

    def test_folds_alef_wasla(self):
        self.assertEqual(unify_letters("\u0671\u0644\u0644\u0647"), "الله")

    def test_folds_alef_maksura(self):
        self.assertEqual(unify_letters("مصطفى"), "مصطفي")

    def test_folds_hamza_carriers(self):
        self.assertEqual(unify_letters("مؤسسة رئيس"), "موسسه رييس")

    def test_ta_marbuta_can_be_kept(self):
        self.assertEqual(unify_letters("فاتورة", ta_marbuta=False), "فاتورة")


class TestCollapseWhitespace(unittest.TestCase):
    def test_collapses_runs_and_nbsp(self):
        self.assertEqual(collapse_whitespace("  أ\u00a0\u00a0ب  ج "), "أ ب ج")


class TestNormalize(unittest.TestCase):
    def test_full_pipeline(self):
        raw = "\u200f\u0623\u064e\u0647\u0640\u0644\u0627\u064b \u0628\u0650\u0643\u0645"
        self.assertEqual(normalize(raw), "اهلا بكم")

    def test_is_idempotent(self):
        raw = "\u200f\u0623\u064e\u0647\u0640\u0644\u0627\u064b  \u0628\u0650\u0643\u0645"
        once = normalize(raw)
        self.assertEqual(normalize(once), once)

    def test_flags_turn_steps_off(self):
        self.assertEqual(normalize("أهلا", letters=False), "أهلا")

    def test_folds_ta_marbuta_by_default(self):
        self.assertEqual(normalize("فاتورة 12"), "فاتوره 12")

    def test_keeps_ta_marbuta_when_asked(self):
        self.assertEqual(normalize("فاتورة", ta_marbuta=False), "فاتورة")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            normalize(None)


class TestArabicRatio(unittest.TestCase):
    def test_all_arabic(self):
        self.assertEqual(arabic_ratio("فاتورة"), 1.0)

    def test_no_letters(self):
        self.assertEqual(arabic_ratio("123"), 0.0)

    def test_mixed(self):
        self.assertAlmostEqual(arabic_ratio("ab فاتورة"), 6 / 8)


if __name__ == "__main__":
    unittest.main()
