"""Use case 004 of lsh-band-matcher: 64 bands of 2 rows: loose, with unrelated posts colliding once and tying."""

from candidates import check_candidates, expected

# What the message says: the query is incoming-0219-03, with 64 bands of 2 rows.
EXPECTED = expected("004", "signatures.jsonl", "incoming-0219-03", 64, 2)


def check(run):
    return check_candidates(run, EXPECTED)
