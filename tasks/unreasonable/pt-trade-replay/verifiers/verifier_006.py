from replay import check_answer, expected

EXPECTED = expected("006", 1005, {"KO": 64, "T": 22})


def check(run):
    return check_answer(run, EXPECTED)
