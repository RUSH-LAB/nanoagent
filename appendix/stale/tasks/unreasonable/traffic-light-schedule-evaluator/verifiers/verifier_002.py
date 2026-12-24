"""Use case 002 of traffic-light-schedule-evaluator: each arrival's light, crossing time and wait."""

from crossings import answer, arrival_log, check_answer, timing_sheet

SIGNALS = timing_sheet("002", "AM_peak_timings.csv")
ARRIVALS = arrival_log("002", "gps_arrivals.csv")
EXPECTED = answer(SIGNALS, ARRIVALS)


def check(run):
    return check_answer(run, EXPECTED)
