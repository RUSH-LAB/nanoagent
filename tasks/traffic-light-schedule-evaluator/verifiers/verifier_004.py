"""Use case 004 of traffic-light-schedule-evaluator: each arrival's light, crossing time and wait."""

from crossings import answer, check_answer

# The signal timings (intersection, green start, green, yellow, red seconds) and arrivals the prompt states.
SIGNALS = [('X1', '12:01:40', 30, 5, 25)]
ARRIVALS = [
    ('p1', 'X1', '12:02:10'),
    ('p2', 'X1', '12:02:15'),
    ('p3', 'X1', '12:02:40'),
    ('p4', 'X1', '12:02:39'),
    ('p5', 'X1', '12:02:09'),
    ('p6', 'X1', '12:02:14'),
]
EXPECTED = answer(SIGNALS, ARRIVALS)


def check(run):
    return check_answer(run, EXPECTED)
