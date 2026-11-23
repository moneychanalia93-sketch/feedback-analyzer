import csv

from feedback.analyze import analyze
from feedback.report import build_text, csv_rows, format_table, percent, write_csv
from tests.helpers import TempFolderTestCase

THEMES = {"delivery": ["late"], "price": ["expensive"]}
ROWS = [
    {"id": "1", "date": "2026-01-05", "rating": 1, "comment": "Late and terrible"},
    {"id": "2", "date": "2026-02-09", "rating": 5, "comment": "Great but expensive"},
]


# Tests for step 6b: the text report and report.csv.
class ReportTests(TempFolderTestCase):
    def test_table_columns_are_as_wide_as_their_longest_cell_and_percent_handles_zero(self):
        table = format_table(["name", "n"], [["apple", 3], ["fig", 12]])
        self.assertEqual(table.splitlines(),
                         ["name    n", "-----  --", "apple   3", "fig    12"])
        self.assertEqual(percent(1, 4), "25.0%")
        self.assertEqual(percent(0, 0), "0.0%")

    def test_text_report_has_every_section_and_the_skipped_rows(self):
        text = build_text(analyze(ROWS, THEMES), [(4, "rating must be a whole number from 1 to 5")])
        for title in ("FEEDBACK REPORT", "Rows skipped: 1", "line 4: rating", "Sentiment", "Stars (down)",
                      "Themes", "Top words", "Top two-word phrases", "Mentions per month",
                      "Negative share per month"):
            self.assertIn(title, text)

    def test_only_the_first_five_skipped_rows_are_listed_but_all_are_counted(self):
        bad_rows = [(number, "bad") for number in range(2, 12)]
        text = build_text(analyze(ROWS, THEMES), bad_rows)
        self.assertIn("Rows skipped: 10", text)
        self.assertIn("line 6: bad", text)
        self.assertNotIn("line 7: bad", text)

    def test_csv_rows_cover_every_section(self):
        rows = csv_rows(analyze(ROWS, THEMES), [])
        sections = {row[0] for row in rows}
        self.assertEqual(sections, {"load", "sentiment", "rating_vs_text", "theme", "top_word",
                                    "top_phrase", "trend"})
        self.assertIn(["trend", "delivery", "2026-01", 1, 1], rows)

    def test_report_csv_is_written_with_a_header_and_can_be_read_back(self):
        path = f"{self.folder.name}/report.csv"
        write_csv(path, csv_rows(analyze(ROWS, THEMES), []))
        with open(path, newline="", encoding="utf-8") as handle:
            read = list(csv.reader(handle))
        self.assertEqual(read[0], ["section", "name", "month", "count", "negative"])
        self.assertEqual(read[1], ["load", "comments_read", "", "2", ""])
