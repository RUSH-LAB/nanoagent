"""Use case 005 of binge-watch-planner: the shows and free time its prompt tells, planned with the student's rules."""

from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Westward', None, [(7, 42), (8, 42), (9, 95)]), ('Small Hours', None, [(1, 22), (2, 22), (3, 22)])]
# The free-time blocks, in order.
BLOCKS = [('Monday 08:10', 'Monday 08:55'), ('Monday 17:30', 'Monday 18:15'), ('Monday 18:15', 'Monday 19:15'), ('Wednesday 17:30', 'Wednesday 18:15'), ('Wednesday 18:15', 'Wednesday 19:15'), ('Saturday 09:00', 'Saturday 10:00'), ('Saturday 10:00', 'Saturday 11:00')]
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
