"""Use case 002 of pt-policy-revision: a month of feedback in a file."""

from policy import answer, check_answer, feedback_csv

# The cutoff, candidates and current threshold as the prompt states them; the rows are the feedback.csv of the case.
EXPECTED = answer(feedback_csv("002"), "2026-07-31T00:00:00Z", [50, 60, 65, 70, 75, 80, 101], 65)


def check(run):
    return check_answer(run, EXPECTED)
