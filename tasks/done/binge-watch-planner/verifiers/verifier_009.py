"""Use case 009 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Ashfall', 'Wednesday 22:00', [(5, 55), (6, 55), (7, 48)]), ("Gardeners' Hour", None, [(1, 30), (2, 30), (3, 30)])]
# The watching hours the prompt states (every evening 8 to 10:30pm): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Monday', '20:00', '22:30'), ('Tuesday', '20:00', '22:30'), ('Wednesday', '20:00', '22:30'), ('Thursday', '20:00', '22:30'), ('Friday', '20:00', '22:30'), ('Saturday', '20:00', '22:30'), ('Sunday', '20:00', '22:30')]
BLOCKS = slots("009", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
