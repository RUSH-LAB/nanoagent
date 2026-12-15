from bank import build, check_bank, right_workspace as right_workspace

EXPECTED = build(
    "006",
    [
        ("regents.pdf", [(22, 9, 14), (23, 2, 7)]),
    ],
)


def check(run):
    return check_bank(run, EXPECTED, proof_case="006")
