from bank import build, check_bank

EXPECTED = build(
    "008",
    [
        ("regents.pdf", [(4, 2, 8)]),
        ("regents.pdf", [(4, 9, 13)]),
        ("regents.pdf", [(4, 14, 17)]),
        ("regents.pdf", [(4, 18, 23)]),
    ],
    reading_pages=[1, 2, 3],
)


def check(run):
    return check_bank(run, EXPECTED, reading_case="008")
