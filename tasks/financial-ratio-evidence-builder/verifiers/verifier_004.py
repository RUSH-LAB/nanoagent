"""Use case 004 of financial-ratio-evidence-builder: Pinecrest Software Inc.'s ratios from pinecrest-10k-statements.csv."""

from statements import check_lines, lines

# The ratios the prompt asks for, in its order: (ratio, fiscal year).
ASKED = [('return_on_assets_percent', '2023'), ('return_on_assets_percent', '2024')]
EXPECTED = lines("004", 'pinecrest-10k-statements.csv', 'Pinecrest Software Inc.', ASKED)


def check(run):
    return check_lines(run, EXPECTED)
