"""Use case 009 of sportsbrief-dedup: a pair exactly at the threshold, a pair just under it and a copy that differs only in punctuation, at 4-word shingles and 75%."""

from stories import check_duplicates, expected

# What the message says: the shingle size and the similarity threshold in percent.
SIZE, THRESHOLD = 4, 75
EXPECTED = expected("009", SIZE, THRESHOLD)


def check(run):
    return check_duplicates(run, EXPECTED)
