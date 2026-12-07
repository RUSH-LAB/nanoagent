"""Use case 005 of financial-ratio-evidence-builder: Alpenrand Medical GmbH's ratios from alpenrand-statements.csv."""

from statements import check_lines, lines

# The ratios the prompt asks for, in its order: (ratio, fiscal year).
ASKED = [('current_ratio', '2024'), ('current_ratio', '2023')]
EXPECTED = lines("005", 'alpenrand-statements.csv', 'Alpenrand Medical GmbH', ASKED)


def check(run):
    return check_lines(run, EXPECTED)
