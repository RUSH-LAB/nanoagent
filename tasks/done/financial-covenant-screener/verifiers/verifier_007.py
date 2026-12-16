from covenants import check_screen, expected, from_export

rows = from_export("007", "Credit spreads.csv")
EXPECTED = expected(rows, "FY2025", "4", "2")


def check(run):
    return check_screen(run, EXPECTED)
