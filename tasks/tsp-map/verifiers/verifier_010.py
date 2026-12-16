"""Use case 010 of tsp-map: four places in a straight line and one off it, where the nearest-first walk is longer and
the rounded legs give 1220 m, not the 1221 m of the rounded exact total."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres from the hut, and where the route starts.
PLACES = [
    ("Hut", (0, 0)),
    ("Tower 1", (100, 0)),
    ("Tower 2", (250, 0)),
    ("Tower 3", (430, 0)),
    ("Tower 4", (600, 0)),
    ("Kiosk", (300, 80)),
]
START = "Hut"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
