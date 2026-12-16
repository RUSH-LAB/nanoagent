"""Use case 004 of sportsbrief-dedup: week 1 with 5-word shingles at 70%."""

from stories import check_duplicates, expected

# What the message says: the shingle size and the similarity threshold in percent.
SIZE, THRESHOLD = 5, 70
EXPECTED = expected("004", SIZE, THRESHOLD)


def check(run):
    return check_duplicates(run, EXPECTED)
