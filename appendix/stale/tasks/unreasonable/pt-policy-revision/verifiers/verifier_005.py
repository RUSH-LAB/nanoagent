"""Use case 005 of pt-policy-revision: rows resolved exactly at the cutoff count, ids sort as text."""

from policy import answer, check_answer, feedback_csv

# The cutoff, candidates and current threshold as the prompt states them; the rows are the feedback.csv of the case.
EXPECTED = answer(feedback_csv("005"), "2026-03-05T16:00:00Z", [60, 70, 80, 101], 80)


def check(run):
    return check_answer(run, EXPECTED)
