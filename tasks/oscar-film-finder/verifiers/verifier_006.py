"""Use case 006 of oscar-film-finder: films of 1947 to 1960 that won international_feature, where the honorary awards before 1956 do not count."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(1947, 1960, ['international_feature'], [], [])


def check(run):
    return check_answer(run, EXPECTED)
