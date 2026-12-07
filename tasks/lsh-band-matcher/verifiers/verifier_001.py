"""Use case 001 of lsh-band-matcher: 32 bands of 4 rows: three versions of the release."""

from candidates import check_candidates, expected

# What the message says: the query is incoming-0219-03, with 32 bands of 4 rows.
EXPECTED = expected("001", "signatures.jsonl", "incoming-0219-03", 32, 4)


def check(run):
    return check_candidates(run, EXPECTED)
