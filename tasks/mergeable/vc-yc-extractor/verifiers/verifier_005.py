"""Use case 005 of vc-yc-extractor: Consumer, any batches, 2014 to 2016."""

from extract import check as check_answer
from extract import solve

EXPECTED = solve("Consumer", "any", 2014, 2016)


def check(run):
    return check_answer(run, EXPECTED)
