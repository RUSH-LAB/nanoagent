from covenants import check_screen, expected, from_export

rows = from_export("008", "Credit spreads.csv")
EXPECTED = expected(rows, "FY2025", "3", "2.50")


def check(run):
    return check_screen(run, EXPECTED)
