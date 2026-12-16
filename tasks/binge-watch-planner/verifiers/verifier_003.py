"""Use case 003 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Orbital', None, [(1, 58), (2, 58), (3, 58), (4, 58), (5, 58)]), ('Hollow Pines', 'Wednesday 23:59', [(1, 40), (2, 40)]), ('Night Ferry', None, [(1, 30), (2, 30)])]
# The watching hours the prompt states (every night 9 to 10pm, and Saturday 2 to 3:30pm): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Monday', '21:00', '22:00'), ('Tuesday', '21:00', '22:00'), ('Wednesday', '21:00', '22:00'), ('Thursday', '21:00', '22:00'), ('Friday', '21:00', '22:00'), ('Saturday', '21:00', '22:00'), ('Sunday', '21:00', '22:00'), ('Saturday', '14:00', '15:30')]
BLOCKS = slots("003", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
