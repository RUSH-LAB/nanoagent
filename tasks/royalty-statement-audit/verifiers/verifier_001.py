"""Use case 001 of royalty-statement-audit: a debut author checks a hardcover that crossed a tier."""

from royalty import Case

CASE = Case("001")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
