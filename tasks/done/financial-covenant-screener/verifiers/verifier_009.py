from covenants import check_screen, expected, from_export

rows = from_export("009", "Credit spreads.csv")
EXPECTED = expected(rows, "FY2025", "4.25", "1.75")


def check(run):
    return check_screen(run, EXPECTED)
