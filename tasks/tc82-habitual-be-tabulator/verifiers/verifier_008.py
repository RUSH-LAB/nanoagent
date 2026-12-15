"""Use case 008 of tc82-habitual-be-tabulator: habitual be and finna in the Oakland focus group, overlapping matches counted once, flagging 4 or more."""

from markers import check_lines, expected

EXPECTED = expected("008", 4, ["habitual be", "future finna"])


def check(run):
    return check_lines(run, EXPECTED)
