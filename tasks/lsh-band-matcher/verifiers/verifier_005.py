"""Use case 005 of lsh-band-matcher: a dump where one writer was cut off, leaving a signature a value short."""

from candidates import check_candidates, expected

# What the message says: the query is incoming-0219-03, with 32 bands of 4 rows.
EXPECTED = expected("005", "signatures.jsonl", "incoming-0219-03", 32, 4)


def check(run):
    return check_candidates(run, EXPECTED)
