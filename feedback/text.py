"""Step 2: turn a comment into clean words, then drop the filler words."""

import re

from feedback.wordlists import STOP_WORDS


# Lowercase the text, remove apostrophes ("Don't" -> "dont"), and split it into words.
# The pattern keeps only letters, so punctuation and digits disappear.
def clean_text(text):
    text = text.lower().replace("'", "").replace("\u2019", "")
    return re.findall(r"[a-z]+", text)


# Remove filler words like "the" and "was". What is left is what the comment is about.
def remove_stop_words(words):
    return [word for word in words if word not in STOP_WORDS]
