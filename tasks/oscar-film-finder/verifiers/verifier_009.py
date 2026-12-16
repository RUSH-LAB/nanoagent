"""Use case 009 of oscar-film-finder: films of 1980 to 1989 that were nominated for but lost best_picture, directing, actor."""

from oscar import check as check_answer
from oscar import solve

# The conditions the message asks about: film years, and awards won, not won, and nominated for but lost.
EXPECTED = solve(1980, 1989, [], [], ['best_picture', 'directing', 'actor'])


def check(run):
    return check_answer(run, EXPECTED)
