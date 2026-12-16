"""Use case 009 of tc82-habitual-be-tabulator: completive done and finna in the New Orleans audio rooms, the host counted, flagging 3 or more."""

from markers import check_lines, expected

EXPECTED = expected("009", 3, ["completive done", "future finna"])


def check(run):
    return check_lines(run, EXPECTED)
