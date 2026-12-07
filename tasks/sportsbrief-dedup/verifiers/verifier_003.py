"""Use case 003 of sportsbrief-dedup: week 3 with 2-word shingles at 50%."""

from stories import check_duplicates, expected

# What the message says: the shingle size and the similarity threshold in percent.
SIZE, THRESHOLD = 2, 50
EXPECTED = expected("003", SIZE, THRESHOLD)


def check(run):
    return check_duplicates(run, EXPECTED)
