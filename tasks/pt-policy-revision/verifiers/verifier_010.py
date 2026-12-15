from policy import answer, check_answer, feedback_csv

EXPECTED = answer(feedback_csv("010"), "2026-11-02T15:00:00Z", [59, 60, 61, 62], 60)


def check(run):
    return check_answer(run, EXPECTED)
