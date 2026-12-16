"""Use case 010 of tc82-habitual-be-tabulator: negative concord and multiple modals in the Birmingham Word exports, curly quotes left out, flagging 4 or more."""

from markers import check_lines, expected

EXPECTED = expected("010", 4, ["negative concord", "multiple modals"])


def check(run):
    return check_lines(run, EXPECTED)
