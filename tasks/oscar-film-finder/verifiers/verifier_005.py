"""Use case 005 of oscar-film-finder: films of 2025 to 2025 that won casting; did not win best_picture."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(2025, 2025, ['casting'], ['best_picture'], [])


def check(run):
    return check_answer(run, EXPECTED)
