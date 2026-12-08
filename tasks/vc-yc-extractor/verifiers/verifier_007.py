"""Use case 007 of vc-yc-extractor: Education, Winter batches, 2005 to 2026."""

from extract import check as check_answer
from extract import solve

EXPECTED = solve("Education", "Winter", 2005, 2026)


def check(run):
    return check_answer(run, EXPECTED)
