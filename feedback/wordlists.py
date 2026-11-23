"""The word lists. This is rule-based, not machine learning: you can read and edit every word."""

# Common words that say nothing about the topic. They are removed before we count
# words and phrases. "not", "no" and "never" are in this list on purpose: they are
# dropped for counting, but sentiment.py reads the full word list, so negation still works.
STOP_WORDS = set("""
a an the and or but if of to in on at for with from by as is are was were be been being am
it its this that these those i me my we our you your he she they them their there here
have has had do does did will would can could should just very really so too also than then
when what which who how about into over after before up out all any some more most much many
one get got im ive thats only still even again always every each other another
not no never dont didnt doesnt isnt wasnt cant wont couldnt arent werent wouldnt shouldnt
cannot hardly
""".split())

# Words that show a good feeling.
POSITIVE = set("""
good great excellent amazing love loved loves fast quick quickly perfect happy helpful friendly
easy smooth nice awesome fantastic best wonderful recommend recommended sturdy durable
affordable reliable satisfied pleased impressed polite prompt superb brilliant solid
comfortable intuitive thanks thank fair worth better improved
""".split())

# Words that show a bad feeling.
NEGATIVE = set("""
bad terrible awful horrible poor worst hate hated slow late delayed delay broken damaged
defective faulty rude useless disappointed disappointing expensive overpriced crash crashes
crashed bug bugs problem problems confusing difficult unhelpful flimsy missing lost wrong
annoying frustrating frustrated waste scam complaint cracked scratched worse pricey ignored
refused
""".split())

# Words that flip the meaning of a feeling word that comes right after them.
# The tokenizer removes apostrophes, so "don't" arrives here as "dont".
NEGATORS = set("""
not no never cannot hardly dont doesnt didnt isnt wasnt arent werent cant wont couldnt
wouldnt shouldnt
""".split())
