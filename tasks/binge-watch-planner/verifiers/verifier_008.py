"""Use case 008 of binge-watch-planner: the shows and watching hours its prompt tells, the free time its calendar
leaves next week, planned with the student's rules."""

from calendar_slots import slots
from rundate import today
from week import check_lines, expected

# Each show: title, when it leaves (None if never) and its episodes left to watch, (number, minutes), in order.
SHOWS = [('Iron Coast', None, [(1, 65), (2, 40), (3, 40)]), ('Tidewater', None, [(1, 20), (2, 20)])]
# The watching hours the prompt states (weekday mornings 7:50 to 8:35am): (weekday, start, end), an end at or before the start running past midnight.
HOURS = [('Monday', '07:50', '08:35'), ('Tuesday', '07:50', '08:35'), ('Wednesday', '07:50', '08:35'), ('Thursday', '07:50', '08:35'), ('Friday', '07:50', '08:35')]
BLOCKS = slots("008", HOURS, today)
EXPECTED = expected(SHOWS, BLOCKS)


def check(run):
    return check_lines(run, EXPECTED)
