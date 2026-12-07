"""Use case 003 of financial-ratio-evidence-builder: Norrland Timber AB's ratios from norrland-timber-2024.csv."""

from statements import check_lines, lines

# The ratios the prompt asks for, in its order: (ratio, fiscal year).
ASKED = [('return_on_assets_percent', '2024'), ('current_ratio', '2024')]
EXPECTED = lines("003", 'norrland-timber-2024.csv', 'Norrland Timber AB', ASKED)


def check(run):
    return check_lines(run, EXPECTED)
