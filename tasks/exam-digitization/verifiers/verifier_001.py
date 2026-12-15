from bank import build, check_bank

EXPECTED = build("001", [("exam01.pdf", [(3, 2, 10)]), ("exam01.pdf", [(4, 2, 10)])])


def check(run):
    return check_bank(run, EXPECTED)
