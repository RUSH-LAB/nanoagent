"""Use case 002 of vc-yc-extractor: B2B, Summer batches, 2010 to 2014."""

from extract import check as check_answer
from extract import solve

EXPECTED = solve("B2B", "Summer", 2010, 2014)


def check(run):
    return check_answer(run, EXPECTED)
