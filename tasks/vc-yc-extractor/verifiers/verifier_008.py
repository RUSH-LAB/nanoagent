"""Use case 008 of vc-yc-extractor: B2B, Winter batches, 2012 to 2013."""

from extract import check as check_answer
from extract import solve

EXPECTED = solve("B2B", "Winter", 2012, 2013)


def check(run):
    return check_answer(run, EXPECTED)
