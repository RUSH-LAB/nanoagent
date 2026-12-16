"""Use case 010 of sportsbrief-dedup: single-word shingles at 90%: reordered sentences are copies, and an attendance figure written two ways is not."""

from stories import check_duplicates, expected

# What the message says: the shingle size and the similarity threshold in percent.
SIZE, THRESHOLD = 1, 90
EXPECTED = expected("010", SIZE, THRESHOLD)


def check(run):
    return check_duplicates(run, EXPECTED)
