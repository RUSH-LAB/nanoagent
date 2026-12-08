"""Use case 006 of vc-yc-extractor: Real Estate and Construction, any batches, 2005 to 2026."""

from extract import check as check_answer
from extract import solve

EXPECTED = solve("Real Estate and Construction", "any", 2005, 2026)


def check(run):
    return check_answer(run, EXPECTED)
