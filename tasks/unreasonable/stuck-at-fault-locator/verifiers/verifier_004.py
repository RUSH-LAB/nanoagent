"""Use case 004 of stuck-at-fault-locator."""

from fault import check_fault, diagnosis

EXPECTED, ACCEPTED = diagnosis("004")


def check(run):
    return check_fault(run, ACCEPTED)
