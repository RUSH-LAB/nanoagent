"""Use case 001 of tc82-habitual-be-tabulator: every marker per speaker in the Atlanta sessions, flagging totals of 8 or more."""

from markers import check_lines, expected

EXPECTED = expected("001", 8)


def check(run):
    return check_lines(run, EXPECTED)
