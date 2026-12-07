"""Use case 003 of binge-watch-planner: the shows and free time its prompt tells, planned with the student's rules."""

from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Orbital', None, [(1, 58), (2, 58), (3, 58), (4, 58), (5, 58)]), ('Hollow Pines', 'Wednesday 23:59', [(1, 40), (2, 40)]), ('Night Ferry', None, [(1, 30), (2, 30)])]
# The free-time blocks, in order.
BLOCKS = [('Monday 21:00', 'Monday 22:00'), ('Tuesday 21:00', 'Tuesday 22:00'), ('Thursday 21:00', 'Thursday 22:00'), ('Saturday 14:00', 'Saturday 15:30')]
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
