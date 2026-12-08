"""Use case 006 of lsh-band-matcher: the storm coverage, 100 values in 20 bands of 5 rows: the wire original first, two lightly edited copies tied on different bands."""

from candidates import check_candidates, expected

# What the message says: the query is ap-kyw-0611-storm-1018, with 20 bands of 5 rows.
EXPECTED = expected("006", "signatures.jsonl", "ap-kyw-0611-storm-1018", 20, 5)


def check(run):
    return check_candidates(run, EXPECTED)
