"""Use case 006 of tsp-map: seven places, where going to the nearest drop each time gives a longer ride."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres, and where the route starts.
PLACES = [
    ("Shop", (410, 260)),
    ("Dental surgery", (520, 180)),
    ("Mrs Okafor", (300, 410)),
    ("Care home", (610, 330)),
    ("School office", (190, 250)),
    ("Library", (470, 470)),
    ("Vet", (360, 120)),
]
START = "Shop"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
