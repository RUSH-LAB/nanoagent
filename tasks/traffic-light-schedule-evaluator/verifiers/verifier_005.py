"""Use case 005 of traffic-light-schedule-evaluator: each arrival's light, crossing time and wait."""

from crossings import answer, check_answer

# The signal timings (intersection, green start, green, yellow, red seconds) and arrivals the prompt states.
SIGNALS = [('Route 9 & Mill Rd', '6:00:00', 50, 4, 36)]
ARRIVALS = [
    ('bus 14', 'Route 9 & Mill Rd', '14:37:12'),
    ('bus 22', 'Route 9 & Mill Rd', '14:37:55'),
    ('bus 31', 'Route 9 & Mill Rd', '17:02:03'),
    ('bus 40', 'Route 9 & Mill Rd', '17:58:30'),
]
EXPECTED = answer(SIGNALS, ARRIVALS)


def check(run):
    return check_answer(run, EXPECTED)
