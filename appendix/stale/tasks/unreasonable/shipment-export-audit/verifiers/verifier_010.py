"""Use case 010 of shipment-export-audit."""

from audit import answer, check_answer

EXPECTED = answer("010")


def check(run):
    return check_answer(run, EXPECTED)
