"""Use case 007 of lsh-band-matcher: shop listings, 64 values in 8 bands of 8 rows: the 16 oz listing shares most values with the query but no whole band."""

from candidates import check_candidates, expected

# What the message says: the query is mug-speckled-12oz-oatmeal, with 8 bands of 8 rows.
EXPECTED = expected("007", "signatures.jsonl", "mug-speckled-12oz-oatmeal", 8, 8)


def check(run):
    return check_candidates(run, EXPECTED)
