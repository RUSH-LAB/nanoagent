from replay import check_answer, expected

EXPECTED = expected("009", 2500, {"DIS": 98, "KO": 73})


def check(run):
    return check_answer(run, EXPECTED)
