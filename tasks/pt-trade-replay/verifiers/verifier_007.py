from replay import check_answer, expected

EXPECTED = expected("007", 4000, {"INTC": 23.60, "F": 11.15})


def check(run):
    return check_answer(run, EXPECTED)
