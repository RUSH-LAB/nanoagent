"""Use case 001 of binge-watch-planner: the shows and free time its prompt tells, planned with the student's rules."""

from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Glass Harbour', 'Tuesday 21:00', [(7, 45), (8, 60), (9, 50), (10, 40)]), ('The Ninth Kitchen', None, [(1, 30), (2, 30), (3, 60)]), ('Saltmarsh', None, [(1, 25), (2, 50)])]
# The free-time blocks, in order.
BLOCKS = [('Monday 19:00', 'Monday 19:45'), ('Monday 20:00', 'Monday 21:00'), ('Tuesday 20:00', 'Tuesday 21:00'), ('Tuesday 21:00', 'Tuesday 22:00'), ('Wednesday 23:00', 'Thursday 00:40'), ('Friday 19:00', 'Friday 20:00'), ('Saturday 10:00', 'Saturday 11:00')]
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
