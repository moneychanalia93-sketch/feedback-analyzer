"""Write fake customer comments to a CSV file: python -m feedback seed. All data is made up."""

import csv
import json
import random
from datetime import date, timedelta

START = date(2026, 1, 1)
DAYS = 181  # January to June
SENTIMENTS = ["positive", "negative", "neutral"]
STARS = {"positive": [4, 5, 5], "negative": [1, 1, 2], "neutral": [3]}


# Read the sentence templates. Shape: {"price": {"positive": [...], ...}, "closers": {...}, "sarcasm": [...]}.
def load_phrases(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


# Pick a feeling for a comment. On purpose, delivery gets more negative in March and April,
# so the monthly trend table has something to show.
def pick_sentiment(rng, theme, day):
    weights = [45, 40, 15]
    if theme == "delivery" and day.month in (3, 4):
        weights = [20, 65, 15]
    return rng.choices(SENTIMENTS, weights)[0]


# Pick a star rating that usually matches the feeling. 10% of the time it is random,
# like a real customer who clicks the wrong star.
def pick_rating(rng, sentiment):
    if rng.random() < 0.10:
        return rng.randint(1, 5)
    return rng.choice(STARS[sentiment])


# Build one fake comment: one or two theme sentences and sometimes a closing line.
# About 4 in 100 comments are sarcastic complaints, which this tool cannot understand.
# Returns (comment, rating).
def make_comment(rng, phrases, theme_names, day):
    if rng.random() < 0.04:
        return rng.choice(phrases["sarcasm"]), 1
    chosen = [rng.choice(theme_names)]
    if rng.random() < 0.20:
        chosen = rng.sample(theme_names, 2)
    sentiment = pick_sentiment(rng, chosen[0], day)
    parts = [rng.choice(phrases[theme][sentiment]) for theme in chosen]
    if rng.random() < 0.5:
        parts.append(rng.choice(phrases["closers"][sentiment]))
    return " ".join(parts), pick_rating(rng, sentiment)


# Make `count` fake rows. The same seed number always gives the same rows.
def make_rows(count, phrases, seed=42):
    rng = random.Random(seed)
    theme_names = [name for name in phrases if name not in ("closers", "sarcasm")]
    days = sorted(START + timedelta(days=rng.randrange(DAYS)) for _ in range(count))
    rows = []
    for number, day in enumerate(days, start=1):
        comment, rating = make_comment(rng, phrases, theme_names, day)
        rows.append([number, day.isoformat(), rating, comment])
    return rows


# Write the rows to a CSV file with the four columns the analyzer expects.
def write_sample(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "date", "rating", "comment"])
        writer.writerows(rows)
