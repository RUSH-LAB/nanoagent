"""Use case 006 of tc82-habitual-be-tabulator: habitual be and negative concord in the Detroit recordings, unclosed quotes left out, flagging 5 or more."""

from markers import check_lines, expected

EXPECTED = expected("006", 5, ["habitual be", "negative concord"])


def check(run):
    return check_lines(run, EXPECTED)
