"""Use case 001 of sportsbrief-dedup: week 1 at 3-word shingles and 70%."""

from stories import check_duplicates, expected

# What the message says: the shingle size and the similarity threshold in percent.
SIZE, THRESHOLD = 3, 70
EXPECTED = expected("001", SIZE, THRESHOLD)


def check(run):
    return check_duplicates(run, EXPECTED)
