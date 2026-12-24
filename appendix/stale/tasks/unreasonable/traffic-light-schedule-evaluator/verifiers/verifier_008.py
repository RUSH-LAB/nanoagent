"""Use case 008: one result per stop-line observation, not per bus."""

from crossings import answer, arrival_log, check_answer, timing_sheet

SIGNALS = timing_sheet("008", "shuttle_plans.csv")
ARRIVALS = arrival_log("008", "stop_line_log.csv")
EXPECTED = answer(SIGNALS, ARRIVALS)


def check(run):
    return check_answer(run, EXPECTED)
