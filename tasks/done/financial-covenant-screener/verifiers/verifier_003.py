"""Use case 003 of financial-covenant-screener: one borrower's figures in the message, both ratios exactly on their limits."""

from covenants import check_screen, expected, from_message

# What the message says: each figure in millions.
TOLD = from_message([
    ('Kessler Tool & Die', 'Debt', '19.125'),
    ('Kessler Tool & Die', 'EBITDA', '5.1'),
    ('Kessler Tool & Die', 'EBIT', '3.75'),
    ('Kessler Tool & Die', 'Interest expense', '1.25'),
])
EXPECTED = expected(TOLD, "FY2024", "3.75", "3.00")


def check(run):
    return check_screen(run, EXPECTED)
