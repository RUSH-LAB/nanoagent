"""Use case 005 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Westward', None, [(7, 42), (8, 42), (9, 95)]), ('Small Hours', None, [(1, 22), (2, 22), (3, 22)])]
# The watching hours the prompt states (weekdays 8:10 to 8:55am and 5:30 to 7:15pm, and Saturday 9 to 11am): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Monday', '08:10', '08:55'), ('Tuesday', '08:10', '08:55'), ('Wednesday', '08:10', '08:55'), ('Thursday', '08:10', '08:55'), ('Friday', '08:10', '08:55'), ('Monday', '17:30', '19:15'), ('Tuesday', '17:30', '19:15'), ('Wednesday', '17:30', '19:15'), ('Thursday', '17:30', '19:15'), ('Friday', '17:30', '19:15'), ('Saturday', '09:00', '11:00')]
BLOCKS = slots("005", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
