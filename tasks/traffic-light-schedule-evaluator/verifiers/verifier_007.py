"""Use case 007: the midnight log starts several cycles before the reference green."""

from crossings import answer, arrival_log, check_answer

SIGNALS = [("Foundry Lane", "00:03:41", 19, 4, 24)]
EXPECTED = answer(SIGNALS, arrival_log("007", "night_shift.csv"))


def check(run):
    return check_answer(run, EXPECTED)
