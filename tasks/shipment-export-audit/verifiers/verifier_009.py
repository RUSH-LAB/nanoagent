"""Use case 009 of shipment-export-audit."""

from audit import answer, check_answer

EXPECTED = answer("009")


def check(run):
    return check_answer(run, EXPECTED)
