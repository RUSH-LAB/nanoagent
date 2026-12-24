"""Use case 001 of traffic-light-schedule-evaluator: each arrival's light, crossing time and wait."""

from crossings import answer, check_answer

# The signal timings (intersection, green start, green, yellow, red seconds) and arrivals the prompt states.
SIGNALS = [('Main & 3rd', '7:00:00', 20, 5, 15), ('Oak & 9th', '7:00:07', 10, 3, 7)]
ARRIVALS = [
    ('car 1', 'Main & 3rd', '7:00:00'),
    ('car 3', 'Main & 3rd', '7:00:25'),
    ('car 5', 'Main & 3rd', '7:00:40'),
    ('car 7', 'Main & 3rd', '7:01:00'),
    ('car 9', 'Main & 3rd', '7:01:19'),
    ('car 11', 'Main & 3rd', '7:01:20'),
    ('car 2', 'Oak & 9th', '7:00:17'),
    ('car 4', 'Oak & 9th', '7:00:07'),
    ('car 6', 'Oak & 9th', '7:00:26'),
    ('car 8', 'Oak & 9th', '7:00:37'),
    ('car 10', 'Oak & 9th', '7:00:47'),
    ('car 12', 'Oak & 9th', '7:00:20'),
]
EXPECTED = answer(SIGNALS, ARRIVALS)


def check(run):
    return check_answer(run, EXPECTED)
