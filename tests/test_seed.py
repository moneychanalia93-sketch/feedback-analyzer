import os

from feedback.loader import load_comments
from feedback.seed import load_phrases, make_rows, write_sample
from tests.helpers import ROOT, TempFolderTestCase

PHRASES = load_phrases(os.path.join(ROOT, "data", "seed_phrases.json"))


# Tests for the fake-data command.
class SeedTests(TempFolderTestCase):
    def test_the_same_seed_gives_the_same_rows_and_another_seed_differs(self):
        self.assertEqual(make_rows(50, PHRASES, seed=7), make_rows(50, PHRASES, seed=7))
        self.assertNotEqual(make_rows(50, PHRASES, seed=7), make_rows(50, PHRASES, seed=8))

    def test_rows_are_numbered_from_1_and_dates_stay_in_january_to_june_2026(self):
        rows = make_rows(500, PHRASES)
        self.assertEqual([row[0] for row in rows], list(range(1, 501)))
        self.assertTrue(all("2026-01-01" <= row[1] <= "2026-06-30" for row in rows))
        self.assertTrue(all(1 <= row[2] <= 5 for row in rows))

    def test_the_file_it_writes_passes_the_loader_with_no_bad_rows(self):
        path = os.path.join(self.folder.name, "sample.csv")
        write_sample(path, make_rows(500, PHRASES))
        good, bad = load_comments(path)
        self.assertEqual((len(good), len(bad)), (500, 0))
