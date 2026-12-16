"""Use case 006 of sportsbrief-dedup: an export sorted by outlet, with story IDs out of publication order and two stories published in the same minute."""

from stories import check_duplicates, expected

# What the message says: the shingle size and the similarity threshold in percent.
SIZE, THRESHOLD = 3, 70
EXPECTED = expected("006", SIZE, THRESHOLD)


def check(run):
    return check_duplicates(run, EXPECTED)
