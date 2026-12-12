"""Use case 008 of tsp-map: eight places, the most of any case."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres, and where the route starts.
PLACES = [
    ("Van", (150, 90)),
    ("Library", (60, 210)),
    ("Gym", (330, 40)),
    ("Union", (210, 260)),
    ("Chemistry", (380, 190)),
    ("Halls", (20, 70)),
    ("Arts", (270, 330)),
    ("Medicine", (400, 300)),
]
START = "Van"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
