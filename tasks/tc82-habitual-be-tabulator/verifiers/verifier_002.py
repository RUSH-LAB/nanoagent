"""Use case 002 of tc82-habitual-be-tabulator: habitual be per barbershop regular, flagging 7 or more, which nobody reaches."""

from markers import check_lines, expected

EXPECTED = expected("002", 7, ["habitual be"])


def check(run):
    return check_lines(run, EXPECTED)
