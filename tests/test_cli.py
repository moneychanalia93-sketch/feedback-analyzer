import contextlib
import io
import os
import subprocess
import sys

from feedback.cli import main
from tests.helpers import HEADER, ROOT, TempFolderTestCase


# Tests for the command line. main() is called directly, so no new process is needed.
class CliTests(TempFolderTestCase):
    # Helper: run main() with the given arguments, return (exit_code, printed_text, error_text).
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_seed_writes_the_file_and_says_so(self):
        path = os.path.join(self.folder.name, "s.csv")
        code, out, _ = self.run_cli("seed", "--count", "20", "--out", path)
        self.assertEqual(code, 0)
        self.assertIn("Wrote 20 fake comments", out)
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(len(handle.readlines()), 21)
        code, _, err = self.run_cli("seed", "--count", "0", "--out", path)
        self.assertEqual(code, 1)
        self.assertIn("error:", err)

    def test_analyze_prints_the_report_reports_bad_rows_and_saves_report_csv(self):
        source = os.path.join(ROOT, "examples", "small.csv")
        report = os.path.join(self.folder.name, "r.csv")
        code, out, _ = self.run_cli("analyze", source, "--report", report)
        self.assertEqual(code, 0)
        self.assertIn("Comments read: 7    Rows skipped: 3", out)
        self.assertTrue(os.path.getsize(report) > 0)

    def test_analyze_a_missing_file_or_a_file_with_no_good_rows_returns_1(self):
        code, _, err = self.run_cli("analyze", os.path.join(self.folder.name, "nope.csv"))
        self.assertEqual(code, 1)
        self.assertIn("error:", err)
        only_bad = self.write_file("bad.csv", HEADER + "1,not-a-date,3,Fine\n")
        code, _, err = self.run_cli("analyze", only_bad, "--report", os.path.join(self.folder.name, "r.csv"))
        self.assertEqual(code, 1)
        self.assertIn("no valid comments", err)

    def test_evaluate_prints_the_accuracy_lines(self):
        code, out, _ = self.run_cli("evaluate")
        self.assertEqual(code, 0)
        self.assertIn("Sentiment accuracy:", out)
        self.assertIn("Theme exact match:", out)

    def test_running_the_package_with_python_dash_m_works(self):
        done = subprocess.run([sys.executable, "-m", "feedback", "--help"], cwd=ROOT,
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0)
        self.assertIn("seed", done.stdout)
