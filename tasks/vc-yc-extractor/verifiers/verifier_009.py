"""Use case 009 of vc-yc-extractor: Consumer, Winter batches, 2016 to 2017."""

from extract import check as check_answer
from extract import solve

EXPECTED = solve("Consumer", "Winter", 2016, 2017)


def check(run):
    return check_answer(run, EXPECTED)
