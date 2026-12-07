"""Use case 001 of financial-ratio-evidence-builder: Harbor Lane Foods Inc.'s ratios from harbor-lane-foods-financials.csv."""

from statements import check_lines, lines

# The ratios the prompt asks for, in its order: (ratio, fiscal year).
ASKED = [('return_on_assets_percent', '2024')]
EXPECTED = lines("001", 'harbor-lane-foods-financials.csv', 'Harbor Lane Foods Inc.', ASKED)


def check(run):
    return check_lines(run, EXPECTED)
