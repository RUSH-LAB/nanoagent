"""Use case 005 of vc-data-normalizer: each company in dollars with its round and batch, and the totals."""

from startups import answer, check_answer, sheet

RECORDS = sheet("005", "seed_watchlist.csv")
EXPECTED = answer(RECORDS)


def check(run):
    return check_answer(run, EXPECTED)
