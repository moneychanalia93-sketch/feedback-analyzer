import unittest

from feedback.sentiment import rating_label, sentiment_label, sentiment_score
from feedback.text import clean_text


# Helper: text in, label out (the same two steps the pipeline runs).
def label(text):
    return sentiment_label(clean_text(text))


# Tests for step 5: sentiment from word lists, negation, and the star rating.
class SentimentTests(unittest.TestCase):
    def test_positive_negative_and_neutral_and_good_plus_bad_cancel_out(self):
        self.assertEqual(label("Great and fast"), "positive")
        self.assertEqual(label("Terrible and slow"), "negative")
        self.assertEqual(label("It arrived on Tuesday"), "neutral")
        self.assertEqual(sentiment_score(clean_text("good but slow")), 0)

    def test_not_good_counts_as_negative_and_not_bad_as_positive(self):
        self.assertEqual(label("The app is not good"), "negative")
        self.assertEqual(label("Not bad"), "positive")

    def test_contractions_with_or_without_an_apostrophe_are_negations_and_reach_one_filler_word(self):
        self.assertEqual(label("I didn't love it"), "negative")
        self.assertEqual(label("It isnt helpful"), "negative")
        self.assertEqual(label("not very good"), "negative")

    def test_known_limit_negation_too_far_away_is_missed(self):
        # shortcut test: "not at all good" is really negative, but "not" is 3 words back.
        self.assertEqual(label("not at all good"), "positive")

    def test_known_limit_sarcasm_is_read_literally(self):
        self.assertEqual(label("Oh great, it broke again"), "positive")

    def test_stars_become_labels(self):
        self.assertEqual([rating_label(stars) for stars in (1, 2, 3, 4, 5)],
                         ["negative", "negative", "neutral", "positive", "positive"])
