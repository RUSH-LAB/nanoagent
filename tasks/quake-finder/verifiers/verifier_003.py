"""Use case 003 of quake-finder: magnitude 6.0+ within 400 km of Lima, local year 2007."""

from found import answer, check_answer

# The USGS catalog events near the question, saved once: (id, time in ms, magnitude, latitude, longitude).
EVENTS = [
    ('usp000fjta', 1187221257890, '8', -13.386, -76.603),
    ('usp000fjva', 1187241416150, '6.4', -14.282, -76.127),
    ('usp000fjx3', 1187264141790, '6', -14.286, -76.214),
    ('usp000fk1e', 1187356693220, '5.9', -13.605, -76.6),
    ('usp000fk32', 1187405555400, '6', -13.805, -76.291),
]
EXPECTED = answer("Lima", 2007, "6.0", 400, EVENTS)


def check(run):
    return check_answer(run, EXPECTED)
