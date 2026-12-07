"""Use case 003 of tsp-map: four shortest loops tie; any is right."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres, and where the route starts.
PLACES = [
    ("North gate", (240, 80)),
    ("West bed", (140, 180)),
    ("Fountain", (240, 180)),
    ("East bed", (340, 180)),
    ("South gate", (240, 280)),
]
START = "North gate"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
