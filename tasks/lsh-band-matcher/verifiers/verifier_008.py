"""Use case 008 of lsh-band-matcher: a half-finished re-index: the query and an article before it have 96 values where 32 bands of 4 rows need 128."""

from candidates import check_candidates, expected

# What the message says: the query is kb-draft-duo-new-phone-rewrite, with 32 bands of 4 rows.
EXPECTED = expected("008", "signatures.jsonl", "kb-draft-duo-new-phone-rewrite", 32, 4)


def check(run):
    return check_candidates(run, EXPECTED)
