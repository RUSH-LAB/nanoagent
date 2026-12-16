from constraints import answer, check_answer, proposal

EXPECTED = answer(0.25, 0.45, 0.10, ["NEE", "DUK", "V", "JNJ"], *proposal("007"))


def check(run):
    return check_answer(run, EXPECTED)
