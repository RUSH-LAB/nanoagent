"""Use case 010 of royalty-statement-audit: an author's agent checks a year with every complication at once."""

from royalty import Case

CASE = Case("010")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
