"""Use case 003 of lsh-band-matcher: 8 bands of 16 rows: only the closest version collides."""

from candidates import check_candidates, expected

# What the message says: the query is incoming-0219-03, with 8 bands of 16 rows.
EXPECTED = expected("003", "signatures.jsonl", "incoming-0219-03", 8, 16)


def check(run):
    return check_candidates(run, EXPECTED)
