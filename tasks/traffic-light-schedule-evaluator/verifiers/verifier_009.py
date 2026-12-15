"""Use case 009: minute-spaced arrivals drift through a 59-second cycle."""

from crossings import answer, arrival_log, check_answer

SIGNALS = [("Dock Road", "10:00:00", 26, 3, 30)]
EXPECTED = answer(SIGNALS, arrival_log("009", "dispatch_log.csv"))


def check(run):
    return check_answer(run, EXPECTED)
