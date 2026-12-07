"""Use case 002 of lsh-band-matcher: 16 bands of 8 rows: fewer, stricter collisions."""

from candidates import check_candidates, expected

# What the message says: the query is incoming-0219-03, with 16 bands of 8 rows.
EXPECTED = expected("002", "signatures.jsonl", "incoming-0219-03", 16, 8)


def check(run):
    return check_candidates(run, EXPECTED)
