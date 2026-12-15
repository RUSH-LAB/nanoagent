from statements import check_lines, lines

ASKED = [('return_on_assets_percent', '2025'), ('return_on_assets_percent', '2024'), ('return_on_assets_percent', '2023')]
EXPECTED = lines("009", "Pinehaven annual summary.csv", "Pinehaven Works", ASKED)


def check(run):
    return check_lines(run, EXPECTED)
