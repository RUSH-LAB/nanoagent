"""Use case 003 of pt-policy-revision: 40 and 70 tie, and 70 is nearer the current 90."""

from policy import answer, check_answer, feedback_csv

# The cutoff, candidates and current threshold as the prompt states them; the rows are the feedback.csv of the case.
EXPECTED = answer(feedback_csv("003"), "2026-05-10T00:00:00Z", [40, 50, 70, 90, 101], 90)


def check(run):
    return check_answer(run, EXPECTED)
