"""Use case 006 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Lantern Street', 'Saturday 21:00', [(4, 40), (5, 40), (6, 40)]), ('Copperfield Kids', None, [(1, 35), (2, 35), (3, 35)])]
# The watching hours the prompt states (Friday and Saturday 7 to 9:30pm, and Sunday 3 to 4pm): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Friday', '19:00', '21:30'), ('Saturday', '19:00', '21:30'), ('Sunday', '15:00', '16:00')]
BLOCKS = slots("006", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
