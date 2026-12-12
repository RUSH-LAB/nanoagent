"""Use case 005 of shipment-export-audit."""

from audit import answer, check_answer

EXPECTED = answer("005")


def check(run):
    return check_answer(run, EXPECTED)
