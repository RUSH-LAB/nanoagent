"""Use case 003 of shipment-export-audit."""

from audit import answer, check_answer

EXPECTED = answer("003")


def check(run):
    return check_answer(run, EXPECTED)
