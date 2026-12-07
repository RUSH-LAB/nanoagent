"""Use case 002 of financial-ratio-evidence-builder: Kestrel Outdoor Co.'s ratios from kestrel-balance-sheet.csv."""

from statements import check_lines, lines

# The ratios the prompt asks for, in its order: (ratio, fiscal year).
ASKED = [('current_ratio', '2024')]
EXPECTED = lines("002", 'kestrel-balance-sheet.csv', 'Kestrel Outdoor Co.', ASKED)


def check(run):
    return check_lines(run, EXPECTED)
