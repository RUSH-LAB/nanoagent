from policy import answer, check_answer, feedback_csv

EXPECTED = answer(feedback_csv("008"), "2026-11-30T23:59:00Z", [0, 50, 95, 101], 50)


def check(run):
    return check_answer(run, EXPECTED)
