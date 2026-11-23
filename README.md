# feedback-analyzer

A small command-line tool that reads customer comments from a CSV file and reports what customers talk about (themes) and how they feel (sentiment).

**It is rule-based word lists, not ML.** There is no machine learning and no language model. Every rule is a word in a list you can read and edit.

It uses only the Python standard library (`csv`, `json`, `re`, `collections`, `argparse`, `unittest`). There is nothing to install. Python 3.13 was used; any recent Python 3 should work.

> Built with AI assistance (Kiro). I designed the rules, reviewed the code, and ran the tests.
> This is a learning project. It has not been used in production. All data in it is fake.

## What it does

- Loads a CSV with the columns `id, date, rating, comment`. Bad rows are skipped, counted and listed.
- Cleans each comment into lowercase words and removes stop words (filler like "the" and "was").
- Counts the top words and the top two-word phrases.
- Tags each comment with themes (`delivery`, `price`, `quality`, `support`, `app`) from keywords in `data/themes.json`.
- Scores sentiment from a small positive list and a small negative list, with basic negation ("not good" counts as negative), and compares it with the star rating.
- Shows how often each theme is mentioned each month, and how often negatively.
- Prints the report as text tables and saves it as `report.csv`.
- Has a `seed` command that writes 500 fake comments (repeatable), and an `evaluate` command that measures accuracy on 60 comments labelled by hand.

## Run it (3 commands)

Run these from the project folder. If `python` is not on your PATH, use `py` or the full path to `python.exe`.

```powershell
python -m feedback seed                          # writes sample_comments.csv (500 fake comments)
python -m feedback analyze sample_comments.csv   # prints the report, saves report.csv
python -m unittest discover -s tests -t .        # runs the tests
```

Real output of the first command:

```
Wrote 500 fake comments to sample_comments.csv (seed 42)
```

Options: `seed --count 100 --out other.csv --seed 7`, and `analyze FILE --top 5 --report mine.csv --themes my_themes.json`. The same seed number always gives the same file. `sample_comments.csv` and `report.csv` are ignored by git.

## Example: a small input and its real output

`examples/small.csv` has ten rows. Three of them are bad on purpose: an impossible date (`2026-02-30`), a rating of `9`, and an empty comment.

```
id,date,rating,comment
1,2026-01-05,5,The delivery was fast and the package arrived early.
2,2026-01-09,1,The app crashes every time I open it.
3,2026-02-14,2,Way too expensive. Not worth the money.
4,2026-02-30,4,Great support team.
5,2026-03-02,9,Fine.
6,2026-03-11,4,"Not bad, the price is fair."
7,2026-03-20,3,
8,2026-04-01,5,"Love the quality, very sturdy."
9,2026-04-18,1,The delivery was late and the driver was rude.
10,2026-04-22,5,"Excellent customer service, they replied fast."
```

```powershell
python -m feedback analyze examples/small.csv --top 5
```

```
FEEDBACK REPORT

Comments read: 7    Rows skipped: 3

Skipped rows (first 5):
  line 5: date must be a real date like 2026-03-15
  line 6: rating must be a whole number from 1 to 5
  line 8: comment must be 1 to 1000 characters

Sentiment (from the words)
sentiment  comments  share
---------  --------  -----
positive          4  57.1%
neutral           0   0.0%
negative          3  42.9%

Stars (down) against words (across)
stars say  positive  neutral  negative
---------  --------  -------  --------
positive          4        0         0
neutral           0        0         0
negative          0        0         3
Stars and words agree on 7 of 7 comments (100.0%).

Themes
theme     comments  share  negative  negative share
--------  --------  -----  --------  --------------
delivery         2  28.6%         1           50.0%
price            2  28.6%         1           50.0%
quality          1  14.3%         0            0.0%
support          2  28.6%         1           50.0%
app              1  14.3%         1          100.0%

Top words
word      count
--------  -----
delivery      2
fast          2
app           1
arrived       1
bad           1

Top two-word phrases
phrase            count
----------------  -----
app crashes           1
arrived early         1
bad price             1
crashes time          1
customer service      1
...
```

(The monthly trend tables follow in the real output. This copy stops there to stay short. "bad price" comes from "Not bad, the price is fair": the tool removes stop words first, so "not" is gone and "bad" ends up next to "price". Phrases are a rough view, not a reading of the sentence.)

## Real output on the 500 fake comments

Seed 42, `python -m feedback analyze sample_comments.csv`. Parts of the report:

```
Comments read: 500    Rows skipped: 0

Sentiment (from the words)
sentiment  comments  share
---------  --------  -----
positive        210  42.0%
neutral          82  16.4%
negative        208  41.6%

Stars (down) against words (across)
stars say  positive  neutral  negative
---------  --------  -------  --------
positive        193        1         7
neutral           3       64         7
negative         14       17       194
Stars and words agree on 451 of 500 comments (90.2%).

Themes
theme     comments  share  negative  negative share
--------  --------  -----  --------  --------------
delivery       134  26.8%        72           53.7%
price          116  23.2%        49           42.2%
quality        117  23.4%        56           47.9%
support        135  27.0%        50           37.0%
app            106  21.2%        39           36.8%

Negative share per month (negative mentions / mentions)
month    delivery  price  quality  support    app
-------  --------  -----  -------  -------  -----
2026-01     50.0%  41.4%    56.5%    52.0%  29.4%
2026-02     52.4%  50.0%    61.1%    23.8%  58.8%
2026-03     77.3%  45.8%    50.0%    36.0%  22.2%
2026-04     40.0%  27.3%    28.6%    27.3%  33.3%
2026-05     54.2%  33.3%    42.1%    38.9%  44.4%
2026-06     50.0%  50.0%    50.0%    41.7%  33.3%
```

How to read this honestly: the seed command builds comments from short templates. It makes delivery complaints more likely in March and April on purpose, so the trend table has something to show. March shows the jump (77.3%). April does not, because each cell holds only about 25 comments and small samples are noisy. The 90.2% agreement between stars and words is high because the fake stars were generated to match the fake comments, plus 10% random noise. It says nothing about real customers. The accuracy section below is the real test.

`report.csv` holds the same numbers in one long table (`section, name, month, count, negative`), so a spreadsheet can filter it by section.

## How well does it work? (real numbers)

`python -m feedback evaluate` runs the rules on 60 comments in `data/labelled.csv`. I labelled them by hand, with the themes and the overall feeling I would give each one. Result of one run:

```
Sentiment accuracy: 43/60 = 71.7%
Theme exact match:  56/60 = 93.3%

Per theme (right / false alarms / missed)
theme     right  false alarm  missed
--------  -----  -----------  ------
delivery     16            0       2
price        13            1       0
quality       9            0       1
support      11            0       0
app          11            0       0
```

"Theme exact match" means the tool found exactly the expected set of themes for the comment. The command also prints every miss (19 comments). Here are some of them:

```
L17  Oh great, another late delivery. Thanks a lot.
    sentiment: expected negative | found positive
L09  The support team never replied to my emails.
    sentiment: expected negative | found neutral
L46  Never had a problem with the app, very reliable.
    sentiment: expected positive | found neutral
L52  I like the app but the delivery was slow.
    sentiment: expected neutral | found negative
L05  The material feels cheap and flimsy.
    themes: expected quality | found price, quality
L43  Product stopped working after a week.
    themes: expected quality | found none
    sentiment: expected negative | found neutral
```

Why it misses:

- **Words that are not in the lists (11 of the 17 sentiment misses).** "Login keeps failing", "the screen freezes", "it arrived on time": no listed feeling word, so the answer is neutral. The fix is a longer list, and every new word risks a new error.
- **Sarcasm (2).** "Oh great, another late delivery. Thanks a lot." reads as positive. The other one has no listed word at all. A word list cannot hear tone.
- **A listed word used in another sense (2).** "The agent solved my problem" counts "problem" as negative. "Fixed the bugs, works smoothly now" counts "bugs" as negative, and "smoothly" is not in the list (only "smooth").
- **Negation reaches only 2 words back (1).** "Never had a problem" is missed because "never" is 3 words before "problem".
- **Mixed feelings (1).** "I like the app but the delivery was slow" has one good and one bad part; the tool sees only the bad word.
- **Themes (4 misses).** A theme needs a keyword. "Waited three weeks and still nothing" has none. "cheap" is a price keyword, but here it describes quality.

I wrote the word lists and `themes.json` before I wrote the labelled comments, and I did not change them after the first run. So the numbers above are not tuned to the test set. The same person wrote the keywords and the test comments, so the theme score is probably better than it would be on real customer text. With 60 comments, one comment is 1.7 points: treat the numbers as a rough guide.

## How the pipeline works (6 steps)

```
CSV file
  1. load and check   -> good rows, bad rows (skipped and counted)          loader.py
  2. clean text       -> lowercase words, no punctuation                    text.py
  3. count            -> stop words removed, then top words and phrases     text.py, counts.py
  4. tag themes       -> keywords from themes.json                          themes.py
  5. sentiment        -> word lists + negation, compared with the stars     sentiment.py
  6. trend and report -> per month and theme, text tables, report.csv       trend.py, report.py
```

1. **Load and check.** Each row must have a unique id, a real date written `YYYY-MM-DD`, a rating from 1 to 5, and a comment of 1 to 1000 characters. A bad row is not loaded. It is counted, and the report lists the first five with their line number and reason. A file with a missing column stops with an error.
2. **Clean.** Lowercase, remove apostrophes (`don't` becomes `dont`), keep only letters, split into words.
3. **Count.** Remove stop words, then count single words and pairs of neighbouring words (two-word phrases). Sentiment (step 5) uses the words from step 2, before stop words are removed, because "not" is a stop word and negation needs it.
4. **Tag themes.** A comment gets a theme if any of its words is in that theme's keyword list. A comment can have several themes or none.
5. **Sentiment.** Add +1 for each word in the positive list and -1 for each word in the negative list. If a negator ("not", "never", "dont", and so on) is one of the 2 words before it, the sign flips. Above 0 is positive, below 0 is negative, 0 is neutral. Stars 4 and 5 count as positive, 3 as neutral, 1 and 2 as negative. The report shows the two side by side.
6. **Trend and report.** Count mentions and negative mentions for each month and theme. Print the tables and save `report.csv`.

## What it does not do

- It is word lists, not ML. It knows only the words in `wordlists.py` and `themes.json`. A word that is not in a list does nothing.
- It cannot understand sarcasm, jokes or tone.
- Negation looks back only 2 words. "not at all good" is read as positive.
- English only. No stemming ("smooth" and "smoothly" are different words), no spelling correction, no emoji.
- Themes need an exact keyword match. A comment about delivery that uses none of the keywords gets no theme.
- Two-word phrases are made after stop words are removed, so some phrases are words that were not really next to each other.
- All data is fake. The seed comes from templates, so results on it do not show how the tool does on real customers. The evaluation set has only 60 comments, written by the same person who wrote the rules.
- Input limits: one CSV file, read fully into memory. It is fine for thousands of comments, not millions.
- No web page, no charts, no database.

## Run the tests

```powershell
python -m unittest discover -s tests -t .
```

Real result: `Ran 49 tests ... OK`. They cover the loader (good and bad rows), cleaning, stop words, word counts, phrase counts, theme tagging, negation, sentiment against the star rating, the monthly trend, the report text and CSV, the seed command, the evaluation, and the command line.

## Files

```
feedback/loader.py     read the CSV and check every row
feedback/text.py       clean the text, remove stop words
feedback/wordlists.py  stop words, positive words, negative words, negators
feedback/counts.py     top words and top two-word phrases
feedback/themes.py     read themes.json, tag comments with themes
feedback/sentiment.py  sentiment score with negation, star rating label
feedback/trend.py      mentions per month and theme
feedback/analyze.py    runs the steps on every comment, collects totals
feedback/report.py     text tables and report.csv
feedback/evaluate.py   accuracy on the hand-labelled comments
feedback/seed.py       writes the fake comments
feedback/cli.py        the commands: seed, analyze, evaluate
data/themes.json       the theme keywords (edit this to add a theme)
data/labelled.csv      60 comments labelled by hand
data/seed_phrases.json templates used to make fake comments
examples/small.csv     ten rows, three of them bad on purpose
tests/                 unittest tests
```

## License

MIT. See `LICENSE`.
