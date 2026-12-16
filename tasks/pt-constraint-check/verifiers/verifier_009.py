from constraints import answer, check_answer, proposal

EXPECTED = answer(0.35, 0.55, 0.10, ["CAT", "DE", "T"], *proposal("009"))


def check(run):
    return check_answer(run, EXPECTED)
