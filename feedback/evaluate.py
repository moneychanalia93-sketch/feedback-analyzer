"""Check the rules against comments labelled by hand: python -m feedback evaluate."""

import csv

from feedback.report import format_table, percent
from feedback.sentiment import sentiment_label
from feedback.text import clean_text
from feedback.themes import tag_themes


# Read the hand-labelled file: id, comment, themes (separated by ;), sentiment.
def load_labelled(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["themes"] = [name for name in row["themes"].split(";") if name]
    return rows


# Run the rules on every labelled comment and compare with the expected answer.
# Returns the totals, a count per theme, and the list of comments that were wrong.
def evaluate(rows, themes):
    result = {"total": len(rows), "sentiment_ok": 0, "themes_ok": 0, "misses": [],
              "per_theme": {name: {"right": 0, "false_alarm": 0, "missed": 0} for name in themes}}
    for row in rows:
        words = clean_text(row["comment"])
        found = tag_themes(words, themes)
        sentiment = sentiment_label(words)
        themes_ok = set(found) == set(row["themes"])
        sentiment_ok = sentiment == row["sentiment"]
        result["themes_ok"] += int(themes_ok)
        result["sentiment_ok"] += int(sentiment_ok)
        for name in themes:
            count_theme(result["per_theme"][name], name in row["themes"], name in found)
        if not (themes_ok and sentiment_ok):
            result["misses"].append({"row": row, "found": found, "sentiment": sentiment})
    return result


# Update one theme's counts: right, false alarm (found but not expected), or missed.
def count_theme(counts, expected, found):
    if expected and found:
        counts["right"] += 1
    elif found:
        counts["false_alarm"] += 1
    elif expected:
        counts["missed"] += 1


# Words for a list of themes, or "none".
def theme_text(names):
    return ", ".join(names) if names else "none"


# Turn the result into text: the two accuracy numbers, a table per theme, and every miss.
def format_evaluation(result):
    total = result["total"]
    lines = [f"EVALUATION on {total} hand-labelled comments", "",
             f"Sentiment accuracy: {result['sentiment_ok']}/{total} = "
             f"{percent(result['sentiment_ok'], total)}",
             f"Theme exact match:  {result['themes_ok']}/{total} = "
             f"{percent(result['themes_ok'], total)}", "",
             "Per theme (right / false alarms / missed)"]
    rows = [[name, c["right"], c["false_alarm"], c["missed"]] for name, c in result["per_theme"].items()]
    lines.append(format_table(["theme", "right", "false alarm", "missed"], rows))
    lines += ["", f"Misses ({len(result['misses'])} comments)"]
    for miss in result["misses"]:
        row = miss["row"]
        lines.append(f"{row['id']}  {row['comment']}")
        if set(miss["found"]) != set(row["themes"]):
            lines.append(f"    themes: expected {theme_text(row['themes'])} | "
                         f"found {theme_text(miss['found'])}")
        if miss["sentiment"] != row["sentiment"]:
            lines.append(f"    sentiment: expected {row['sentiment']} | found {miss['sentiment']}")
    return "\n".join(lines)
