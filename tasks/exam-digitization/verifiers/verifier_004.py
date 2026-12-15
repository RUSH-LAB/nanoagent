from bank import build, check_bank

EXPECTED = build("004", [("prac_exam01_all.pdf", [(2, 18, 19)]), ("prac_exam01_all.pdf", [(2, 20, 23)]), ("prac_exam01_all.pdf", [(2, 24, 36), (3, 2, 3)])])


def check(run):
    return check_bank(run, EXPECTED)
