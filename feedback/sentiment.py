"""Step 5: decide if a comment feels positive, negative or neutral, and compare to the stars."""

from feedback.wordlists import NEGATIVE, NEGATORS, POSITIVE

# How many words back we look for a "not". "not very good" is caught, "not at all good" is not.
# shortcut: a fixed window of 2 words, upgrade to real sentence parsing if this matters.
NEGATION_WINDOW = 2


# True if one of the 2 words just before position `index` is a negator like "not".
def is_negated(words, index):
    start = max(0, index - NEGATION_WINDOW)
    return any(word in NEGATORS for word in words[start:index])


# The feeling of one word: +1 positive, -1 negative, 0 for every other word.
def word_value(word):
    if word in POSITIVE:
        return 1
    if word in NEGATIVE:
        return -1
    return 0


# Add up the feeling of every word.
# A negator right before a word flips it, so "not good" counts as -1.
def sentiment_score(words):
    score = 0
    for index, word in enumerate(words):
        value = word_value(word)
        if is_negated(words, index):
            value = -value
        score += value
    return score


# Turn the score into a label. Zero means neutral (no feeling words, or they cancel out).
def sentiment_label(words):
    score = sentiment_score(words)
    if score > 0:
        return "positive"
    if score < 0:
        return "negative"
    return "neutral"


# What the star rating says: 4 and 5 are positive, 3 is neutral, 1 and 2 are negative.
def rating_label(rating):
    if rating >= 4:
        return "positive"
    if rating <= 2:
        return "negative"
    return "neutral"
