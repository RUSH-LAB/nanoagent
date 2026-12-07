"""Use case 004 of vc-yc-extractor: Industrials, any batches, 2014 to 2016."""

from extract import check as check_answer
from extract import solve

EXPECTED = solve("Industrials", "any", 2014, 2016)


def check(run):
    return check_answer(run, EXPECTED)
