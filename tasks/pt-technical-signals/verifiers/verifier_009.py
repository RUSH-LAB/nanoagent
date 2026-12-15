from signals import answer, bars, check_answer

EXPECTED = answer(bars("009", "CZBC.csv"), "2025-04-30", 3, 25, 2)


def check(run):
    return check_answer(run, EXPECTED)
