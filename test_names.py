"""Tests for the normalisation and the grouping. No network needed.

    python -m unittest -v test_names
"""

import unittest

from names import group, key, normalise


class NormaliseTests(unittest.TestCase):
    def test_alef_forms_become_one(self):
        for written in ("أحمد", "إحمد", "آحمد"):
            self.assertEqual(normalise(written), "احمد")

    def test_ta_marbuta_becomes_ha(self):
        self.assertEqual(normalise("فاطمة"), "فاطمه")

    def test_alef_maqsura_becomes_ya(self):
        self.assertEqual(normalise("مصطفى"), "مصطفي")

    def test_harakat_are_removed(self):
        self.assertEqual(normalise("مُحَمَّد"), "محمد")

    def test_tatweel_is_removed(self):
        self.assertEqual(normalise("محـــمد"), "محمد")

    def test_arabic_digits_become_plain(self):
        self.assertEqual(normalise("٠١٠"), "010")

    def test_extra_spaces_collapse(self):
        self.assertEqual(normalise("  علي   حسن "), "علي حسن")

    def test_latin_names_keep_their_letters(self):
        self.assertEqual(normalise("Abdo  Hamdy"), "Abdo Hamdy")


class KeyTests(unittest.TestCase):
    def test_the_space_between_abd_and_rahman_does_not_matter(self):
        self.assertEqual(key("عبد الرحمن"), key("عبدالرحمن"))

    def test_different_names_keep_different_keys(self):
        self.assertNotEqual(key("حسن"), key("حسين"))


class GroupTests(unittest.TestCase):
    def test_groups_the_variants(self):
        groups = group(["أحمد علي", "احمد على", "سارة إبراهيم"])
        self.assertEqual(len(groups), 2)
        self.assertEqual(len(groups[0]), 2)

    def test_biggest_group_comes_first(self):
        groups = group(["أ", "ب", "ب", "ج", "ج", "ج"])
        self.assertEqual(len(groups[0]), 3)


if __name__ == "__main__":
    unittest.main()
