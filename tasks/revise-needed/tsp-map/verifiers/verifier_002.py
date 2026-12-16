"""Use case 002 of tsp-map: the student's trap: going to the nearest bin each time gives 672 m, the shortest is 622 m."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres, and where the route starts.
PLACES = [
    ("Packing station", (215, 128)),
    ("A12", (281, 210)),
    ("B07", (399, 218)),
    ("C03", (190, 225)),
    ("D15", (268, 282)),
    ("E09", (350, 319)),
]
START = "Packing station"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
