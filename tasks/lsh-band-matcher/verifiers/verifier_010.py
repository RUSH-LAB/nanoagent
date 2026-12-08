"""Use case 010 of lsh-band-matcher: blog posts, 100 values in 25 bands of 4 rows: two posts tie on one band, post-1187 before post-984 by doc_id."""

from candidates import check_candidates, expected

# What the message says: the query is draft-brown-butter-banana-bread-2025-update, with 25 bands of 4 rows.
EXPECTED = expected("010", "signatures.jsonl", "draft-brown-butter-banana-bread-2025-update", 25, 4)


def check(run):
    return check_candidates(run, EXPECTED)
