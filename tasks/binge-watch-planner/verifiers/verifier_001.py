"""Use case 001 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Glass Harbour', 'Tuesday 21:00', [(7, 45), (8, 60), (9, 50), (10, 40)]), ('The Ninth Kitchen', None, [(1, 30), (2, 30), (3, 60)]), ('Saltmarsh', None, [(1, 25), (2, 50)])]
# The watching hours the prompt states (every evening 7 to 10pm, and Saturday 10 to 11am): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Monday', '19:00', '22:00'), ('Tuesday', '19:00', '22:00'), ('Wednesday', '19:00', '22:00'), ('Thursday', '19:00', '22:00'), ('Friday', '19:00', '22:00'), ('Saturday', '19:00', '22:00'), ('Sunday', '19:00', '22:00'), ('Saturday', '10:00', '11:00')]
BLOCKS = slots("001", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
