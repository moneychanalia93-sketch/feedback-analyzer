import unittest

from feedback.counts import make_phrases, top_phrases, top_words


# Tests for step 3: counting words and two-word phrases.
class CountTests(unittest.TestCase):
    def test_words_are_counted_across_comments_most_common_first(self):
        lists = [["late", "delivery"], ["late", "box"], ["late"]]
        self.assertEqual(top_words(lists), [("late", 3), ("box", 1), ("delivery", 1)])

    def test_equal_counts_are_sorted_a_to_z_and_the_limit_is_respected(self):
        lists = [["zebra", "apple", "mango"]]
        self.assertEqual(top_words(lists, limit=2), [("apple", 1), ("mango", 1)])

    def test_phrases_pair_each_word_with_the_next_and_one_word_makes_none(self):
        self.assertEqual(make_phrases(["late", "delivery", "again"]), ["late delivery", "delivery again"])
        self.assertEqual(make_phrases(["late"]), [])
        self.assertEqual(make_phrases([]), [])

    def test_phrases_are_counted_and_never_join_two_comments(self):
        lists = [["late", "delivery"], ["late", "delivery"], ["slow", "app"]]
        self.assertEqual(top_phrases(lists), [("late delivery", 2), ("slow app", 1)])
