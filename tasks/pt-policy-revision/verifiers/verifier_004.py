"""Use case 004 of pt-policy-revision: nothing has matured, so every candidate costs 0 and 60 stays."""

from policy import answer, check_answer, feedback_csv

# The cutoff, candidates and current threshold as the prompt states them; the rows are the feedback.csv of the case.
EXPECTED = answer(feedback_csv("004"), "2026-11-25T00:00:00Z", [55, 60, 70, 101], 60)


def check(run):
    return check_answer(run, EXPECTED)
