"""Use case 007 of tsp-map: adding the exact legs and rounding the total gives 229 m, not the 228 m of the rounded legs."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres, and where the route starts.
PLACES = [
    ("Car park", (41, 43)),
    ("Cache 1", (12, 40)),
    ("Cache 2", (55, 18)),
    ("Cache 3", (33, 71)),
    ("Cache 4", (80, 52)),
    ("Cache 5", (7, 9)),
]
START = "Car park"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
