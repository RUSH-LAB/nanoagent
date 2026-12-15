from bank import build, check_bank

EXPECTED = build("005", [("prac_exam_final.pdf", [(6, 15, 29), (7, 2, 31)])])


def check(run):
    return check_bank(run, EXPECTED)
