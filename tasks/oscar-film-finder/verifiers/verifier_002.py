"""Use case 002 of oscar-film-finder: films of 2001 to 2024 that won animated_feature; were nominated for but lost best_picture."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(2001, 2024, ['animated_feature'], [], ['best_picture'])


def check(run):
    return check_answer(run, EXPECTED)
