from policy import answer, check_answer, feedback_csv

EXPECTED = answer(feedback_csv("007"), "2026-05-06T12:00:00Z", [75, 45, 101], 75)


def check(run):
    return check_answer(run, EXPECTED)
