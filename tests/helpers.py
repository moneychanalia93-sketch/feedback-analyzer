"""Shared test helpers: a temporary folder and small CSV files."""

import os
import tempfile
import unittest

HEADER = "id,date,rating,comment\n"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# Base class: every test gets its own empty temporary folder, deleted afterwards.
class TempFolderTestCase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    # Write a text file in the temporary folder and return its path.
    def write_file(self, name, text):
        path = os.path.join(self.folder.name, name)
        with open(path, "w", newline="", encoding="utf-8") as handle:
            handle.write(text)
        return path
