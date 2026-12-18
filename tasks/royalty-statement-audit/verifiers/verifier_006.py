"""Use case 006 of royalty-statement-audit: an author checks a hardcover that crosses two tiers and falls back on returns."""

from royalty import Case

CASE = Case("006")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
