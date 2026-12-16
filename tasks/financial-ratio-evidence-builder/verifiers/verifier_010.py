from statements import check_lines, lines

ASKED = [('return_on_assets_percent', '2025'), ('current_ratio', '2024'), ('current_ratio', '2025')]
EXPECTED = lines("010", "Rookfield investor tables.csv", "Rookfield Components", ASKED)


def check(run):
    return check_lines(run, EXPECTED)
