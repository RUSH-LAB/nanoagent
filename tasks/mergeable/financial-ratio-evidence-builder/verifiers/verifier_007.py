from statements import check_lines, lines

ASKED = [('current_ratio', '2023'), ('current_ratio', '2024'), ('current_ratio', '2025')]
EXPECTED = lines("007", "Glenhaven liquidity.csv", "Glenhaven Solar SPV", ASKED)


def check(run):
    return check_lines(run, EXPECTED)
