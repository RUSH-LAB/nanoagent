"""Use case 002 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Copper Line', 'Thursday 22:00', [(5, 50), (6, 50), (7, 50), (8, 55)])]
# The watching hours the prompt states (weeknights 8 to 10pm): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Monday', '20:00', '22:00'), ('Tuesday', '20:00', '22:00'), ('Wednesday', '20:00', '22:00'), ('Thursday', '20:00', '22:00'), ('Friday', '20:00', '22:00')]
BLOCKS = slots("002", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
