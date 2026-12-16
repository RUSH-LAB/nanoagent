"""Use case 004 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Bright Fields', 'Wednesday 22:00', [(3, 45), (4, 45), (5, 70)]), ('Deep Shelf', None, [(1, 25), (2, 25), (3, 25)]), ('Marrow', None, [(1, 60)])]
# The watching hours the prompt states (weeknights 8 to 10:30pm, Friday until 1am): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Monday', '20:00', '22:30'), ('Tuesday', '20:00', '22:30'), ('Wednesday', '20:00', '22:30'), ('Thursday', '20:00', '22:30'), ('Friday', '20:00', '01:00')]
BLOCKS = slots("004", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
