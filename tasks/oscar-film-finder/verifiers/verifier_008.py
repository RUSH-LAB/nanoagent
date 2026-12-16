"""Use case 008 of oscar-film-finder: films of 1970 to 2020 that won original_song; were nominated for but lost best_picture."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(1970, 2020, ['original_song'], [], ['best_picture'])


def check(run):
    return check_answer(run, EXPECTED)
