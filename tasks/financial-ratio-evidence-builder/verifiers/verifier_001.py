"""Use case 001 of financial-ratio-evidence-builder: B&G Foods, Inc.'s ratios from bgs-fy2024-statements.csv."""

from statements import check_lines, lines

# The ratios the prompt asks for, in its order: (ratio, fiscal year).
ASKED = [('return_on_assets_percent', '2024')]
EXPECTED = lines("001", 'bgs-fy2024-statements.csv', 'B&G Foods, Inc.', ASKED)


def check(run):
    return check_lines(run, EXPECTED)
