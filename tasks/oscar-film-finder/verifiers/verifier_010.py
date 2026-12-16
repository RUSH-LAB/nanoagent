"""Use case 010 of oscar-film-finder: films of 1928 to 2025 that won actor, actress, over every ceremony."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(1928, 2025, ['actor', 'actress'], [], [])


def check(run):
    return check_answer(run, EXPECTED)
