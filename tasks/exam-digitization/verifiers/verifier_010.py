from bank import build, check_bank, right_workspace as right_workspace

EXPECTED = build(
    "010",
    [
        ("regents.pdf", [(11, 2, 17)]),
        ("regents.pdf", [(12, 2, 42)]),
        ("regents.pdf", [(13, 2, 26)]),
        ("regents.pdf", [(14, 2, 14)]),
        ("regents.pdf", [(15, 2, 19)]),
        ("regents.pdf", [(16, 2, 6)]),
    ],
)


def check(run):
    return check_bank(run, EXPECTED, proof_case="010")
