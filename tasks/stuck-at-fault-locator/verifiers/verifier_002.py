"""Use case 002 of stuck-at-fault-locator."""

from fault import check_fault, diagnosis

EXPECTED, ACCEPTED = diagnosis("002")


def check(run):
    return check_fault(run, ACCEPTED)
