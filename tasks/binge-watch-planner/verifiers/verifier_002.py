"""Use case 002 of binge-watch-planner: the shows and free time its prompt tells, planned with the student's rules."""

from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Copper Line', 'Thursday 22:00', [(5, 50), (6, 50), (7, 50), (8, 55)])]
# The free-time blocks, in order.
BLOCKS = [('Monday 20:00', 'Monday 21:00'), ('Tuesday 20:30', 'Tuesday 21:30'), ('Thursday 21:10', 'Thursday 22:00'), ('Friday 20:00', 'Friday 21:00')]
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
