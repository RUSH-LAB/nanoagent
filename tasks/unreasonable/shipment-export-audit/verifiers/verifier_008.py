"""Use case 008 of shipment-export-audit."""

from audit import answer, check_answer

EXPECTED = answer("008")


def check(run):
    return check_answer(run, EXPECTED)
