import json
import os

from feedback.themes import load_themes, tag_themes
from tests.helpers import ROOT, TempFolderTestCase

THEMES = {"delivery": ["late", "package"], "price": ["expensive", "cost"]}


# Tests for step 4: tagging comments with themes.
class ThemeTests(TempFolderTestCase):
    def test_a_keyword_gives_its_theme_a_comment_can_have_two_themes_or_none(self):
        self.assertEqual(tag_themes(["package", "broken"], THEMES), ["delivery"])
        self.assertEqual(tag_themes(["late", "expensive"], THEMES), ["delivery", "price"])
        self.assertEqual(tag_themes(["hello", "world"], THEMES), [])
        self.assertEqual(tag_themes([], THEMES), [])

    def test_the_real_themes_file_loads_with_five_themes(self):
        themes = load_themes(os.path.join(ROOT, "data", "themes.json"))
        self.assertEqual(list(themes), ["delivery", "price", "quality", "support", "app"])

    def test_keywords_are_lowercased_when_loaded(self):
        path = self.write_file("t.json", json.dumps({"price": ["Cost", "PRICE"]}))
        self.assertEqual(load_themes(path), {"price": ["cost", "price"]})

    def test_a_wrong_shape_is_rejected(self):
        for bad in ([], {}, {"price": "cost"}, {"price": [1, 2]}):
            path = self.write_file("t.json", json.dumps(bad))
            with self.assertRaises(ValueError, msg=str(bad)):
                load_themes(path)
