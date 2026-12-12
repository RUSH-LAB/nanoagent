"""Use case 006 of shipment-export-audit."""

from audit import answer, check_answer

EXPECTED = answer("006")


def check(run):
    return check_answer(run, EXPECTED)
