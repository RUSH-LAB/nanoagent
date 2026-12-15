from bank import build, check_bank, right_workspace as right_workspace

EXPECTED = build(
    "003",
    [
        ("regents.pdf", [(3, 4, 19)]),
        ("regents.pdf", [(3, 20, 22)]),
        ("regents.pdf", [(3, 23, 25)]),
    ],
)


def check(run):
    return check_bank(run, EXPECTED, proof_case="003")
