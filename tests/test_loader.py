from feedback.loader import is_real_date, load_comments
from tests.helpers import HEADER, TempFolderTestCase


# Tests for step 1: reading and checking the CSV file.
class LoaderTests(TempFolderTestCase):
    # Helper: write rows under the header, load them, return (good, bad).
    def load(self, rows_text):
        return load_comments(self.write_file("in.csv", HEADER + rows_text))

    def test_good_rows_are_loaded_with_a_number_rating_and_trimmed_text(self):
        good, bad = self.load('1,2026-03-15,5,"  Fast delivery, thanks  "\n2,2026-03-16,1,Bad\n')
        self.assertEqual(bad, [])
        self.assertEqual(good[0], {"id": "1", "date": "2026-03-15", "rating": 5,
                                   "comment": "Fast delivery, thanks"})
        self.assertEqual(len(good), 2)

    def test_bad_ratings_are_skipped(self):
        for rating in ("0", "6", "abc", "3.5", ""):
            good, bad = self.load(f"1,2026-03-15,{rating},Fine\n")
            self.assertEqual(good, [], rating)
            self.assertEqual(len(bad), 1, rating)

    def test_bad_dates_are_skipped(self):
        self.assertTrue(is_real_date("2026-02-28"))
        for date in ("2026-02-30", "2026-1-5", "15/03/2026", "20260315", ""):
            good, bad = self.load(f"1,{date},3,Fine\n")
            self.assertEqual((good, len(bad)), ([], 1), date)

    def test_empty_comment_empty_id_and_duplicate_id_are_skipped_with_their_line_numbers(self):
        good, bad = self.load("1,2026-03-15,3,\n,2026-03-15,3,Fine\n2,2026-03-15,3,Ok\n2,2026-03-16,4,Again\n")
        self.assertEqual([row["id"] for row in good], ["2"])
        self.assertEqual(bad, [(2, "comment must be 1 to 1000 characters"), (3, "id is empty"),
                               (5, "duplicate id")])

    def test_wrong_number_of_columns_is_skipped(self):
        good, bad = self.load("1,2026-03-15,3\n2,2026-03-15,3,Fine,extra\n")
        self.assertEqual(good, [])
        self.assertEqual([reason for line, reason in bad], ["wrong number of columns"] * 2)


    def test_missing_column_stops_the_load(self):
        path = self.write_file("in.csv", "id,date,comment\n1,2026-03-15,Fine\n")
        with self.assertRaises(ValueError) as context:
            load_comments(path)
        self.assertIn("rating", str(context.exception))

    def test_file_saved_by_excel_with_a_bom_still_loads(self):
        path = self.write_file("in.csv", "\ufeff" + HEADER + "1,2026-03-15,3,Fine\n")
        good, bad = load_comments(path)
        self.assertEqual((len(good), len(bad)), (1, 0))
