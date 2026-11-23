"""Step 6b: print the results as plain text tables, and save them as report.csv."""

import csv

LABELS = ["positive", "neutral", "negative"]
SHOW_BAD_ROWS = 5


# "part of whole" as text like "42.5%". A whole of 0 gives "0.0%" instead of an error.
def percent(part, whole):
    return f"{100 * part / whole:.1f}%" if whole else "0.0%"


# Draw a table as text. The first column is left-aligned, the rest are right-aligned.
# Each column is as wide as its longest cell.
def format_table(headers, rows):
    table = [[str(cell) for cell in row] for row in [headers] + rows]
    widths = [max(len(row[i]) for row in table) for i in range(len(headers))]
    lines = []
    for number, row in enumerate(table):
        cells = [row[0].ljust(widths[0])] + [row[i].rjust(widths[i]) for i in range(1, len(row))]
        lines.append("  ".join(cells))
        if number == 0:
            lines.append("  ".join("-" * width for width in widths))
    return "\n".join(lines)


# A title, then the table, with a blank line before it.
def section(title, table):
    return ["", title, table]


# Two tables, one row per month, one column per theme:
# how many mentions, and what share of those mentions were negative ("-" if none).
def trend_tables(trend, theme_names):
    counts, shares = [], []
    for month, themes in trend.items():
        pairs = [themes.get(theme, [0, 0]) for theme in theme_names]
        counts.append([month] + [mentions for mentions, negative in pairs])
        shares.append([month] + [percent(negative, mentions) if mentions else "-"
                                 for mentions, negative in pairs])
    headers = ["month"] + theme_names
    return format_table(headers, counts), format_table(headers, shares)


# Build the whole report as one text. `bad_rows` is the list from the loader.
def build_text(results, bad_rows):
    total = results["total"]
    lines = ["FEEDBACK REPORT", "",
             f"Comments read: {total}    Rows skipped: {len(bad_rows)}"]
    if bad_rows:
        lines += ["", f"Skipped rows (first {SHOW_BAD_ROWS}):"]
        lines += [f"  line {number}: {reason}" for number, reason in bad_rows[:SHOW_BAD_ROWS]]

    rows = [[label, results["sentiments"][label], percent(results["sentiments"][label], total)]
            for label in LABELS]
    lines += section("Sentiment (from the words)", format_table(["sentiment", "comments", "share"], rows))

    rows = [[stars] + [results["pairs"][(stars, words)] for words in LABELS] for stars in LABELS]
    lines += section("Stars (down) against words (across)",
                     format_table(["stars say"] + LABELS, rows))
    lines.append(f"Stars and words agree on {results['agree']} of {total} comments "
                 f"({percent(results['agree'], total)}).")

    rows = [[name, mentions, percent(mentions, total), negative, percent(negative, mentions)]
            for name, (mentions, negative) in results["themes"].items()]
    lines += section("Themes", format_table(
        ["theme", "comments", "share", "negative", "negative share"], rows))

    lines += section("Top words", format_table(["word", "count"], results["top_words"]))
    lines += section("Top two-word phrases", format_table(["phrase", "count"], results["top_phrases"]))

    mentions, negative_share = trend_tables(results["trend"], list(results["themes"]))
    lines += section("Mentions per month", mentions)
    lines += section("Negative share per month (negative mentions / mentions)", negative_share)
    return "\n".join(lines)


# The rows of report.csv: section, name, month, count, negative.
# One long table, so a spreadsheet can filter it by section.
def csv_rows(results, bad_rows):
    rows = [["load", "comments_read", "", results["total"], ""],
            ["load", "rows_skipped", "", len(bad_rows), ""]]
    rows += [["sentiment", label, "", results["sentiments"][label], ""] for label in LABELS]
    rows += [["rating_vs_text", "agree", "", results["agree"], ""],
             ["rating_vs_text", "disagree", "", results["total"] - results["agree"], ""]]
    rows += [["theme", name, "", mentions, negative]
             for name, (mentions, negative) in results["themes"].items()]
    rows += [["top_word", word, "", count, ""] for word, count in results["top_words"]]
    rows += [["top_phrase", phrase, "", count, ""] for phrase, count in results["top_phrases"]]
    for month, month_themes in results["trend"].items():
        for name in results["themes"]:
            if name in month_themes:
                mentions, negative = month_themes[name]
                rows.append(["trend", name, month, mentions, negative])
    return rows


# Save the rows to a CSV file with a header line.
def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["section", "name", "month", "count", "negative"])
        writer.writerows(rows)
