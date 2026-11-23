"""Step 3: count the most common words and the most common two-word phrases."""

from collections import Counter


# Sort key: biggest count first, then A to Z, so equal counts always come out in the same order.
def count_then_alphabet(item):
    return (-item[1], item[0])


# Turn a Counter into a list of (word, count), best first, at most `limit` long.
def ranked(counter, limit):
    return sorted(counter.items(), key=count_then_alphabet)[:limit]


# Count words across many comments. `word_lists` has one list of words per comment.
def top_words(word_lists, limit=10):
    counter = Counter()
    for words in word_lists:
        counter.update(words)
    return ranked(counter, limit)


# Pair each word with the one after it: ["late", "delivery", "again"] -> ["late delivery", "delivery again"].
# A phrase of two words is called a bigram.
def make_phrases(words):
    return [f"{first} {second}" for first, second in zip(words, words[1:])]


# Count two-word phrases across many comments.
# Phrases are made inside one comment only, so the end of one comment never joins the next.
def top_phrases(word_lists, limit=10):
    counter = Counter()
    for words in word_lists:
        counter.update(make_phrases(words))
    return ranked(counter, limit)
