"""Use case 003 of royalty-statement-audit: an agent checks deep-discount sales and a quarter of heavy returns."""

from royalty import Case

CASE = Case("003")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
