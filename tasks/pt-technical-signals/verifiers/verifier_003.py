"""Use case 003 of pt-technical-signals: eight closes told in the prompt, as of 2026-01-13."""

from signals import answer, check_answer

# The closes the prompt tells.
PRICES = [('2026-01-05', 100.0), ('2026-01-06', 102.0), ('2026-01-07', 99.0), ('2026-01-08', 101.0), ('2026-01-09', 104.0), ('2026-01-12', 103.0), ('2026-01-13', 107.0), ('2026-01-14', 50.0)]
EXPECTED = answer(PRICES, "2026-01-13", 2, 4, 3)


def check(run):
    return check_answer(run, EXPECTED)
