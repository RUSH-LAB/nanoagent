from signals import answer, bars, check_answer

EXPECTED = answer(bars("010", "KO.csv"), "2024-12-31", 20, 63, 30)


def check(run):
    return check_answer(run, EXPECTED)
