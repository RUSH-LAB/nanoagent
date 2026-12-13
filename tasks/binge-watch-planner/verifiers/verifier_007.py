"""Use case 007 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Red Meridian', None, [(1, 50), (2, 50), (3, 50), (4, 50)]), ('Quiet Valley', 'Sunday 18:00', [(1, 45), (2, 45)]), ('Snowmelt', 'Sunday 23:00', [(1, 60), (2, 60), (3, 60)]), ('Harbour Lights', 'Sunday 20:00', [(1, 40)])]
# The watching hours the prompt states (every evening 7 to 10pm, Friday until 2am): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Monday', '19:00', '22:00'), ('Tuesday', '19:00', '22:00'), ('Wednesday', '19:00', '22:00'), ('Thursday', '19:00', '22:00'), ('Saturday', '19:00', '22:00'), ('Sunday', '19:00', '22:00'), ('Friday', '19:00', '02:00')]
BLOCKS = slots("007", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
