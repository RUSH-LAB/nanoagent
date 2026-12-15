"""Use case 003 of tc82-habitual-be-tabulator: negative concord and multiple modals in the Memphis groups, flagging 4 or more."""

from markers import check_lines, expected

EXPECTED = expected("003", 4, ["negative concord", "multiple modals"])


def check(run):
    return check_lines(run, EXPECTED)
