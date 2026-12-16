"""Use case 005 of tsp-map: the start is given last, the nearest stake first is 714 m against 711 m, and the unrounded total would round to 710."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres, and where the route starts.
PLACES = [
    ("Stake 1", (361, 71)),
    ("Stake 2", (323, 200)),
    ("Stake 3", (427, 218)),
    ("Stake 4", (146, 224)),
    ("Truck", (202, 207)),
]
START = "Truck"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
