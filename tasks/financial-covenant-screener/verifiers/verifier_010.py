from covenants import check_screen, expected, from_export

rows = from_export("010", "Credit spreads.csv")
EXPECTED = expected(rows, "FY2025", "2.35", "3.1")


def check(run):
    return check_screen(run, EXPECTED)
