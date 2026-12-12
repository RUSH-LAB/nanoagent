"""Use case 008 of sportsbrief-dedup: one-line ticker briefs, most of them no longer than the shingle, at 5-word shingles and 60%."""

from stories import check_duplicates, expected

# What the message says: the shingle size and the similarity threshold in percent.
SIZE, THRESHOLD = 5, 60
EXPECTED = expected("008", SIZE, THRESHOLD)


def check(run):
    return check_duplicates(run, EXPECTED)
