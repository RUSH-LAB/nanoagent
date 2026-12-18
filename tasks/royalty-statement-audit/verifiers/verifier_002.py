"""Use case 002 of royalty-statement-audit: a spouse checks a cookbook that earned out its advance."""

from royalty import Case

CASE = Case("002")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
