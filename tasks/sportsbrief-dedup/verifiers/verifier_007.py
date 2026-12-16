"""Use case 007 of sportsbrief-dedup: a running game story republished with new scores, so every close pair is an update and nothing is redundant."""

from stories import check_duplicates, expected

# What the message says: the shingle size and the similarity threshold in percent.
SIZE, THRESHOLD = 3, 60
EXPECTED = expected("007", SIZE, THRESHOLD)


def check(run):
    return check_duplicates(run, EXPECTED)
