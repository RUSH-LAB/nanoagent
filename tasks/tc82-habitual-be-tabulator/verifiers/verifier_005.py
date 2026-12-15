"""Use case 005 of tc82-habitual-be-tabulator: habitual be and completive done in the Bronzeville interviews, interviewers left out, flagging 4 or more."""

from markers import check_lines, expected

EXPECTED = expected("005", 4, ["habitual be", "completive done"])


def check(run):
    return check_lines(run, EXPECTED)
