"""Step 1: read the CSV file. Bad rows are skipped and counted, never silently dropped."""

import csv
from datetime import datetime

COLUMNS = ["id", "date", "rating", "comment"]
MAX_COMMENT_LENGTH = 1000


# True only for a real date written exactly like 2026-03-15.
# We check the length too, because Python also accepts looser spellings.
def is_real_date(value):
    if len(value) != 10:
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return False
    return True


# Check one row. Returns a clean dict, or raises ValueError with the reason.
def check_row(row):
    if None in row or None in row.values():
        raise ValueError("wrong number of columns")
    row = {name: value.strip() for name, value in row.items()}
    if not row["id"]:
        raise ValueError("id is empty")
    if not is_real_date(row["date"]):
        raise ValueError("date must be a real date like 2026-03-15")
    if row["rating"] not in ("1", "2", "3", "4", "5"):
        raise ValueError("rating must be a whole number from 1 to 5")
    if not row["comment"] or len(row["comment"]) > MAX_COMMENT_LENGTH:
        raise ValueError(f"comment must be 1 to {MAX_COMMENT_LENGTH} characters")
    row["rating"] = int(row["rating"])
    return row


# Read the whole file. Returns (good_rows, bad_rows).
# bad_rows is a list of (line_number, reason) so the report can show what was skipped.
# A file with the wrong header raises ValueError, because then no row can be trusted.
def load_comments(path):
    good, bad, seen_ids = [], [], set()
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = [name for name in COLUMNS if name not in (reader.fieldnames or [])]
        if missing:
            raise ValueError("missing column(s): " + ", ".join(missing))
        for row in reader:
            try:
                clean = check_row(row)
                if clean["id"] in seen_ids:
                    raise ValueError("duplicate id")
            except ValueError as error:
                bad.append((reader.line_num, str(error)))
                continue
            seen_ids.add(clean["id"])
            good.append({name: clean[name] for name in COLUMNS})
    return good, bad
