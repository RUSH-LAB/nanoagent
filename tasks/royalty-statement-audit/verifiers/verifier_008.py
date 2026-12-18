"""Use case 008 of royalty-statement-audit: an author checks reserves held before and after earning out the advance."""

from royalty import Case

CASE = Case("008")
EXPECTED = CASE.expected


def check(run):
    return CASE.check(run)
