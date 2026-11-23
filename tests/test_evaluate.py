import os

from feedback.evaluate import evaluate, format_evaluation, load_labelled
from tests.helpers import ROOT, TempFolderTestCase

THEMES = {"delivery": ["late"], "price": ["expensive"]}


# Tests for the accuracy check on hand-labelled comments.
class EvaluateTests(TempFolderTestCase):
    def test_labelled_file_is_read_and_themes_are_split_on_semicolons(self):
        path = self.write_file("l.csv", 'id,comment,themes,sentiment\nA,"Late, expensive",delivery;price,negative\nB,Hi,,neutral\n')
        rows = load_labelled(path)
        self.assertEqual(rows[0]["themes"], ["delivery", "price"])
        self.assertEqual(rows[1]["themes"], [])

    def test_right_and_wrong_answers_are_counted_and_the_miss_is_kept(self):
        rows = [
            {"id": "A", "comment": "Late and terrible", "themes": ["delivery"], "sentiment": "negative"},
            {"id": "B", "comment": "Great, another late box, thanks", "themes": ["delivery"],
             "sentiment": "negative"},
        ]
        result = evaluate(rows, THEMES)
        self.assertEqual((result["total"], result["sentiment_ok"], result["themes_ok"]), (2, 1, 2))
        self.assertEqual([miss["row"]["id"] for miss in result["misses"]], ["B"])
        self.assertEqual(result["per_theme"]["delivery"], {"right": 2, "false_alarm": 0, "missed": 0})

    def test_the_printed_evaluation_shows_accuracy_and_lists_misses(self):
        rows = [{"id": "B", "comment": "Great, another late box, thanks", "themes": ["price"],
                 "sentiment": "negative"}]
        text = format_evaluation(evaluate(rows, THEMES))
        self.assertIn("Sentiment accuracy: 0/1 = 0.0%", text)
        self.assertIn("themes: expected price | found delivery", text)
        self.assertIn("sentiment: expected negative | found positive", text)

    def test_the_real_labelled_file_has_60_comments(self):
        rows = load_labelled(os.path.join(ROOT, "data", "labelled.csv"))
        self.assertEqual(len(rows), 60)
        self.assertEqual(len({row["id"] for row in rows}), 60)
