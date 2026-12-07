"""Use case 002 of lsh-band-matcher: the water utility's dump, 16 bands of 8 rows."""

from candidates import check_candidates, expected

# What the message says: the query is incoming-0305-11, with 16 bands of 8 rows.
EXPECTED = expected("002", "signatures.jsonl", "incoming-0305-11", 16, 8)


def check(run):
    return check_candidates(run, EXPECTED)
