from statements import check_lines, lines

ASKED = [('return_on_assets_percent', '2025')]
EXPECTED = lines("006", "Orchid group extracts.csv", "Orchid Dockworks", ASKED)


def check(run):
    return check_lines(run, EXPECTED)
