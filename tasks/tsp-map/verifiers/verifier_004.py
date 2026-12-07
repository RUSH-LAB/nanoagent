"""Use case 004 of tsp-map: three stops: the nearest house first is 574 m, the shortest is 512 m, and the unrounded total would round to 511."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres, and where the route starts.
PLACES = [
    ("Office", (99, 85)),
    ("Maple Street", (212, 171)),
    ("Oak Avenue", (106, 191)),
    ("Birch Lane", (186, 298)),
]
START = "Office"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
