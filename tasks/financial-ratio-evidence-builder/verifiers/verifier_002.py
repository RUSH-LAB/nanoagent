"""Use case 002 of financial-ratio-evidence-builder: W.W. Grainger, Inc.'s ratios from Grainger balance sheet 2021.csv."""

from statements import check_lines, lines

# The ratios the prompt asks for, in its order: (ratio, fiscal year).
ASKED = [('current_ratio', '2021')]
EXPECTED = lines("002", 'Grainger balance sheet 2021.csv', 'W.W. Grainger, Inc.', ASKED)


def check(run):
    return check_lines(run, EXPECTED)
