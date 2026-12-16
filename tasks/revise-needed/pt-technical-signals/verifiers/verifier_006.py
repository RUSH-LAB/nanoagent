from signals import answer, bars, check_answer

EXPECTED = answer(bars("006", "KO.csv"), "2025-03-15", 12, 60, 9)


def check(run):
    return check_answer(run, EXPECTED)
