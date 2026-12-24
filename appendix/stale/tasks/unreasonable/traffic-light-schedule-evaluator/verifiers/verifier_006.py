"""Use case 006: simultaneous arrivals at three offset signals."""

from crossings import answer, check_answer, timing_sheet

SIGNALS = timing_sheet("006", "gate_timings.csv")
ARRIVALS = [("Ada", "Canal Gate", "07:30:29"), ("Ben", "Market Gate", "07:30:29"), ("Jo", "Lock Gate", "07:30:29")]
EXPECTED = answer(SIGNALS, ARRIVALS)


def check(run):
    return check_answer(run, EXPECTED)
