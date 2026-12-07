"""Use case 010 of vc-yc-extractor: Healthcare, Summer batches, 2017 to 2020."""

from extract import check as check_answer
from extract import solve

EXPECTED = solve("Healthcare", "Summer", 2017, 2020)


def check(run):
    return check_answer(run, EXPECTED)
