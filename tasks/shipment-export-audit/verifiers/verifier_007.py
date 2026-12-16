"""Use case 007 of shipment-export-audit."""

from audit import answer, check_answer

EXPECTED = answer("007")


def check(run):
    return check_answer(run, EXPECTED)
