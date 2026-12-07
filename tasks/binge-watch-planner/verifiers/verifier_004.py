"""Use case 004 of binge-watch-planner: the shows and free time its prompt tells, planned with the student's rules."""

from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Bright Fields', 'Wednesday 22:00', [(3, 45), (4, 45), (5, 70)]), ('Deep Shelf', None, [(1, 25), (2, 25), (3, 25)]), ('Marrow', None, [(1, 60)])]
# The free-time blocks, in order.
BLOCKS = [('Tuesday 20:00', 'Tuesday 20:50'), ('Wednesday 21:00', 'Wednesday 22:20'), ('Friday 23:35', 'Saturday 01:00')]
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
