import os
import unittest

from feedback.text import clean_text, remove_stop_words
from feedback.themes import load_themes
from feedback.wordlists import NEGATIVE, NEGATORS, POSITIVE, STOP_WORDS
from tests.helpers import ROOT


# Tests for step 2: cleaning text and removing stop words.
class TextTests(unittest.TestCase):
    def test_text_is_lowercased_punctuation_removed_and_apostrophes_joined(self):
        self.assertEqual(clean_text("Great!!! Fast, cheap & GOOD..."), ["great", "fast", "cheap", "good"])
        self.assertEqual(clean_text("Don't and DON\u2019T"), ["dont", "and", "dont"])

    def test_digits_and_empty_text_give_no_words(self):
        self.assertEqual(clean_text("3 days, 100%"), ["days"])
        self.assertEqual(clean_text("") + clean_text("!!! ???"), [])

    def test_stop_words_are_removed_and_order_is_kept(self):
        words = clean_text("The delivery was very late")
        self.assertEqual(remove_stop_words(words), ["delivery", "late"])

    def test_negators_are_stop_words_but_cleaning_keeps_them(self):
        words = clean_text("Not good")
        self.assertEqual(words, ["not", "good"])
        self.assertEqual(remove_stop_words(words), ["good"])

    def test_stop_words_never_hide_a_feeling_word_or_a_theme_keyword(self):
        themes = load_themes(os.path.join(ROOT, "data", "themes.json"))
        keywords = {word for words in themes.values() for word in words}
        self.assertEqual(STOP_WORDS & (POSITIVE | NEGATIVE), set())
        self.assertEqual(STOP_WORDS & keywords, set())
        self.assertTrue(NEGATORS <= STOP_WORDS)
