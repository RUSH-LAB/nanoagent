"""Use case 007 of tc82-habitual-be-tabulator: habitual be in the Baltimore visits, modal contexts left out, flagging 4 or more."""

from markers import check_lines, expected

EXPECTED = expected("007", 4, ["habitual be"])


def check(run):
    return check_lines(run, EXPECTED)
