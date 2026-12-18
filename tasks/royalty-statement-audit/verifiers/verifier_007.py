"""Use case 007 of royalty-statement-audit: an executor checks a year with a reissued statement and a payment made the next January."""

from royalty import Case

CASE = Case("007")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
