from bank import build, check_bank, right_workspace as right_workspace

EXPECTED = build("002", [("exam02.pdf", [(4, 2, 11)]), ("exam02.pdf", [(4, 12, 14)])])


def check(run):
    return check_bank(run, EXPECTED, proof_case="002")
