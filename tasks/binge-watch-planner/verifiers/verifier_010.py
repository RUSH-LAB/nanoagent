"""Use case 010 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Paper Lanterns', None, [(1, 40), (2, 40), (3, 40)]), ('Ninefold', None, [(1, 50), (2, 50)]), ('Brightwater Bakes', None, [(8, 25), (9, 25)])]
# The watching hours the prompt states (weekday evenings 7pm to 12:30am, and weekends 11am to noon): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Monday', '19:00', '00:30'), ('Tuesday', '19:00', '00:30'), ('Wednesday', '19:00', '00:30'), ('Thursday', '19:00', '00:30'), ('Friday', '19:00', '00:30'), ('Saturday', '11:00', '12:00'), ('Sunday', '11:00', '12:00')]
BLOCKS = slots("010", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
