"""Use case 005 of royalty-statement-audit: a terse author checks a year with a reissued statement."""

from royalty import Case

CASE = Case("005")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
