"""Use case 003 of vc-data-normalizer: each company in dollars with its round and batch, and the totals."""

from startups import answer, check_answer, sheet

RECORDS = sheet("003", "china_pipeline.csv")
EXPECTED = answer(RECORDS)


def check(run):
    return check_answer(run, EXPECTED)
