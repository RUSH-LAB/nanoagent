from covenants import check_screen, expected, from_export

rows = from_export("006", "Credit spreads.csv")
rows = [row for row in rows if row["company"] in ['Alderwick Mills', 'Elm Bay Textiles']]
EXPECTED = expected(rows, "FY2025", "3.25", "2.75")


def check(run):
    return check_screen(run, EXPECTED)
