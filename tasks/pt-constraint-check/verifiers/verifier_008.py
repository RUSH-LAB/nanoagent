from constraints import answer, check_answer, proposal

EXPECTED = answer(0.40, 0.50, 0.15, ["XOM", "CVX", "KO"], *proposal("008"))


def check(run):
    return check_answer(run, EXPECTED)
