"""Run the steps on every comment and collect the totals the report needs."""

from collections import Counter

from feedback.counts import top_phrases, top_words
from feedback.sentiment import rating_label, sentiment_label
from feedback.text import clean_text, remove_stop_words
from feedback.themes import tag_themes
from feedback.trend import monthly_trend


# Run the steps on one comment (a dict from the loader).
# Sentiment uses ALL the words (so "not" is still there). Counting uses the words
# without stop words, so it is done later, in analyze().
def analyze_comment(row, themes):
    words = clean_text(row["comment"])
    return {
        **row,
        "words": words,
        "themes": tag_themes(words, themes),
        "sentiment": sentiment_label(words),
        "rating_label": rating_label(row["rating"]),
    }


# For each theme: [how many comments mention it, how many of those are negative].
# Every theme from the config is listed, even with 0 comments.
def theme_totals(comments, themes):
    totals = {name: [0, 0] for name in themes}
    for comment in comments:
        for theme in comment["themes"]:
            totals[theme][0] += 1
            if comment["sentiment"] == "negative":
                totals[theme][1] += 1
    return totals


# Analyze all comments. Returns one dict with everything the report prints.
# "pairs" counts (what the stars say, what the words say), for example ("positive", "negative").
def analyze(rows, themes, top=10):
    comments = [analyze_comment(row, themes) for row in rows]
    word_lists = [remove_stop_words(comment["words"]) for comment in comments]
    pairs = Counter((c["rating_label"], c["sentiment"]) for c in comments)
    return {
        "total": len(comments),
        "comments": comments,
        "top_words": top_words(word_lists, top),
        "top_phrases": top_phrases(word_lists, top),
        "themes": theme_totals(comments, themes),
        "sentiments": Counter(c["sentiment"] for c in comments),
        "pairs": pairs,
        "agree": sum(c["rating_label"] == c["sentiment"] for c in comments),
        "trend": monthly_trend(comments),
    }
