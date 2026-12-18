"""Use case 009 of royalty-statement-audit: an agency checks lines at and just below the deep-discount threshold and an ebook promotion."""

from royalty import Case

CASE = Case("009")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
