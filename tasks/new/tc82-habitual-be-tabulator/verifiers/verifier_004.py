"""Use case 004 of tc82-habitual-be-tabulator: every marker per podcast host and caller, quotes left out, flagging 5 or more."""

from markers import check_lines, expected

EXPECTED = expected("004", 5)


def check(run):
    return check_lines(run, EXPECTED)
