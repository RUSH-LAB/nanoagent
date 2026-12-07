"""Use case 005 of sportsbrief-dedup: week 3 at 3-word shingles and a loose 50%."""

from stories import check_duplicates, expected

# What the message says: the shingle size and the similarity threshold in percent.
SIZE, THRESHOLD = 3, 50
EXPECTED = expected("005", SIZE, THRESHOLD)


def check(run):
    return check_duplicates(run, EXPECTED)
