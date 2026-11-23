import unittest

from feedback.analyze import analyze, analyze_comment
from feedback.trend import monthly_trend

THEMES = {"delivery": ["late", "package"], "price": ["expensive"], "app": ["app"]}


# Helper: a comment dict like the pipeline makes (only the fields the trend needs).
def tagged(date, themes, sentiment):
    return {"date": date, "themes": themes, "sentiment": sentiment}


# Tests for step 6a (monthly trend) and for the pipeline that joins all the steps.
class TrendTests(unittest.TestCase):
    def test_mentions_and_negative_mentions_are_grouped_by_month_and_theme(self):
        comments = [tagged("2026-03-01", ["delivery"], "negative"),
                    tagged("2026-03-20", ["delivery"], "positive"),
                    tagged("2026-04-02", ["delivery"], "negative")]
        self.assertEqual(monthly_trend(comments),
                         {"2026-03": {"delivery": [2, 1]}, "2026-04": {"delivery": [1, 1]}})

    def test_a_comment_with_two_themes_counts_once_for_each(self):
        trend = monthly_trend([tagged("2026-03-01", ["delivery", "price"], "negative")])
        self.assertEqual(trend, {"2026-03": {"delivery": [1, 1], "price": [1, 1]}})

    def test_months_come_out_in_date_order_and_themeless_comments_add_nothing(self):
        comments = [tagged("2026-12-01", ["app"], "neutral"), tagged("2026-02-01", [], "negative"),
                    tagged("2026-01-31", ["app"], "neutral")]
        self.assertEqual(list(monthly_trend(comments)), ["2026-01", "2026-12"])


class AnalyzeTests(unittest.TestCase):
    ROWS = [
        {"id": "1", "date": "2026-01-05", "rating": 5, "comment": "The package was not good"},
        {"id": "2", "date": "2026-01-09", "rating": 5, "comment": "Expensive app"},
        {"id": "3", "date": "2026-02-01", "rating": 3, "comment": "Hello"},
    ]

    def test_one_comment_gets_words_themes_sentiment_and_rating_label(self):
        result = analyze_comment(self.ROWS[0], THEMES)
        self.assertEqual(result["words"], ["the", "package", "was", "not", "good"])
        self.assertEqual(result["themes"], ["delivery"])
        self.assertEqual(result["sentiment"], "negative")
        self.assertEqual(result["rating_label"], "positive")

    def test_totals_compare_stars_with_words_and_list_every_theme(self):
        results = analyze(self.ROWS, THEMES)
        self.assertEqual(results["total"], 3)
        # Rows 1 and 2 give 5 stars but negative words. Row 3 is 3 stars and no feeling words.
        self.assertEqual(results["pairs"][("positive", "negative")], 2)
        self.assertEqual(results["agree"], 1)
        self.assertEqual(results["themes"], {"delivery": [1, 1], "price": [1, 1], "app": [1, 1]})

    def test_counting_ignores_stop_words_but_sentiment_still_saw_not(self):
        results = analyze(self.ROWS, THEMES)
        counted = [word for word, count in results["top_words"]]
        self.assertNotIn("the", counted)
        self.assertNotIn("not", counted)
        self.assertIn("package", counted)
