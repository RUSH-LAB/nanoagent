"""Use case 002 of shipment-export-audit."""

from audit import answer, check_answer

EXPECTED = answer("002")


def check(run):
    return check_answer(run, EXPECTED)
