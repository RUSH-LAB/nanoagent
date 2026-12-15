from bank import build, check_bank, right_workspace as right_workspace

EXPECTED = build(
    "007",
    [
        ("regents.pdf", [(5, 4, 17)]),
        ("regents.pdf", [(5, 18, 26)]),
    ],
)


def check(run):
    return check_bank(run, EXPECTED, proof_case="007")
