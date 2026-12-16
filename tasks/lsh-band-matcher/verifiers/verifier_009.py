"""Use case 009 of lsh-band-matcher: essays and a web page, 200 values in 50 bands of 4 rows: one shared band each still makes a candidate, the last band included."""

from candidates import check_candidates, expected

# What the message says: the query is hist2210-essay3-reyes-m, with 50 bands of 4 rows.
EXPECTED = expected("009", "signatures.jsonl", "hist2210-essay3-reyes-m", 50, 4)


def check(run):
    return check_candidates(run, EXPECTED)
