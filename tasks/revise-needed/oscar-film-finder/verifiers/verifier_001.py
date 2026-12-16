"""Use case 001 of oscar-film-finder: films of 2000 to 2024 that won best_picture; did not win directing."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(2000, 2024, ['best_picture'], ['directing'], [])


def check(run):
    return check_answer(run, EXPECTED)
