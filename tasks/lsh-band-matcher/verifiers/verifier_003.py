"""Use case 003 of lsh-band-matcher: the recall notices, 8 bands of 16 rows: a rewritten notice, many equal values, no band."""

from candidates import check_candidates, expected

# What the message says: the query is incoming-0412-07, with 8 bands of 16 rows.
EXPECTED = expected("003", "signatures.jsonl", "incoming-0412-07", 8, 16)


def check(run):
    return check_candidates(run, EXPECTED)
