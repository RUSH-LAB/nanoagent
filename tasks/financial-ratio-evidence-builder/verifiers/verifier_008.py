from statements import check_lines, lines

ASKED = [('current_ratio', '2024'), ('return_on_assets_percent', '2024')]
EXPECTED = lines("008", "Vester Quay - vendor export.csv", "Vester Quay", ASKED)


def check(run):
    return check_lines(run, EXPECTED)
