from signals import answer, bars, check_answer

EXPECTED = answer(bars("008", "FAST.csv"), "2025-06-02", 8, 34, 14)


def check(run):
    return check_answer(run, EXPECTED)
