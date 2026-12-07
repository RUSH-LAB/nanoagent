"""Use case 003 of pt-policy-revision: 40 and 70 tie, and 70 is nearer the current 90."""

from policy import answer, check_answer, row

# The rows, cutoff, candidates and current threshold as the prompt lists them.
FEEDBACK = [
    row("x1", 45, True, "2026-05-02T09:00:00Z", "calibration"),
    row("x2", 55, False, "2026-05-02T09:00:00Z", "calibration"),
    row("x3", 65, True, "2026-05-03T09:00:00Z", "calibration"),
    row("x4", 75, True, "2026-05-03T09:00:00Z", "calibration"),
]
EXPECTED = answer(FEEDBACK, "2026-05-10T00:00:00Z", [40, 50, 70, 90, 101], 90)


def check(run):
    return check_answer(run, EXPECTED)
