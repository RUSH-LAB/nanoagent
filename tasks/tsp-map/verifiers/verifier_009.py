"""Use case 009 of tsp-map: positions measured from the start, two of them west of it, and the rounded legs give 836 m
where the rounded total of the exact legs gives 837 m."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres from the gatehouse (west is negative east),
# and where the route starts.
PLACES = [
    ("Gatehouse", (0, 0)),
    ("Fuel store", (120, 35)),
    ("Loading bay", (-60, 90)),
    ("Skip area", (200, 150)),
    ("Substation", (15, 210)),
    ("Back fence camera", (-140, 160)),
]
START = "Gatehouse"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
