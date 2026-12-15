from policy import answer, check_answer, feedback_csv

EXPECTED = answer(feedback_csv("006"), "2026-09-10T16:00:00Z", [35, 55, 70, 90], 65)


def check(run):
    return check_answer(run, EXPECTED)
