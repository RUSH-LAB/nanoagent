"""Use case 002 of support-refund-desk: decide every refund request in the store's inbox."""

from desk_solver import Case

CASE = Case("002")
EXPECTED = CASE.expected()


def check(run):
    return CASE.check(run)
