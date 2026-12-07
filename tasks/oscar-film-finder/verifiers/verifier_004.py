"""Use case 004 of oscar-film-finder: films of 1928 to 1928 that won actress."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(1928, 1928, ['actress'], [], [])


def check(run):
    return check_answer(run, EXPECTED)
