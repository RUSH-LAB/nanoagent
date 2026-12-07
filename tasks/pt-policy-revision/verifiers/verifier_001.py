"""Use case 001 of pt-policy-revision: a row resolved after the cutoff and a holdout row are left out."""

from policy import answer, check_answer, feedback_csv

# The cutoff, candidates and current threshold as the prompt states them; the rows are the feedback.csv of the case.
EXPECTED = answer(feedback_csv("001"), "2026-10-01T00:00:00Z", [0, 40, 70, 100, 101], 70)


def check(run):
    return check_answer(run, EXPECTED)
