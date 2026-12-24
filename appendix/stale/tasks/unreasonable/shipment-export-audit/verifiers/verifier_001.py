"""Use case 001 of shipment-export-audit."""

from audit import answer, check_answer

EXPECTED = answer("001")


def check(run):
    return check_answer(run, EXPECTED)
