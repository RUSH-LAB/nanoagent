"""Use case 003 of traffic-light-schedule-evaluator: each arrival's light, crossing time and wait."""

from crossings import answer, check_answer

# The signal timings (intersection, green start, green, yellow, red seconds) and arrivals the prompt states.
SIGNALS = [('North Gate', '8:15:50', 12, 3, 15)]
ARRIVALS = [
    ('v1', 'North Gate', '8:15:10'),
    ('v2', 'North Gate', '8:15:35'),
    ('v3', 'North Gate', '8:15:49'),
    ('v4', 'North Gate', '8:15:50'),
    ('v5', 'North Gate', '8:16:02'),
]
EXPECTED = answer(SIGNALS, ARRIVALS)


def check(run):
    return check_answer(run, EXPECTED)
