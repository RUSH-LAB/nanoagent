"""Use case 003 of oscar-film-finder: films of 1950 to 1959 that won cinematography, costume_design."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(1950, 1959, ['cinematography', 'costume_design'], [], [])


def check(run):
    return check_answer(run, EXPECTED)
