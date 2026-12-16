"""Use case 001 of tsp-map: the nearest turbine first gives a longer loop, and the legs are rounded before adding."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres, and where the route starts.
PLACES = [
    ("Base", (289, 27)),
    ("T1", (370, 47)),
    ("T2", (300, 93)),
    ("T3", (30, 157)),
    ("T4", (454, 247)),
]
START = "Base"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
