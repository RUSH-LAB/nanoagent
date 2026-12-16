"""Use case 007 of oscar-film-finder: films of 1968 to 1968 that won actress at the ceremony held in 1969, which honored 1968 and had a tie."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(1968, 1968, ['actress'], [], [])


def check(run):
    return check_answer(run, EXPECTED)
