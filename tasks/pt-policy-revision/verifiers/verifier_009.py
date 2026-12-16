from policy import answer, check_answer, feedback_csv

EXPECTED = answer(feedback_csv("009"), "2026-07-05T00:00:00Z", [71, 75, 85], 73)


def check(run):
    return check_answer(run, EXPECTED)
