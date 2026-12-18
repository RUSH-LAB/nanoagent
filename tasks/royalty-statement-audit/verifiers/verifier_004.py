"""Use case 004 of royalty-statement-audit: an accountant checks reserves against returns."""

from royalty import Case

CASE = Case("004")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
