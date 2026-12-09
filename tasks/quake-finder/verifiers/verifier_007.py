"""Use case 007 of quake-finder: magnitude 5.0+ within 100 km of Reykjavik, local year 2010."""

from found import answer, check_answer

# The USGS catalog events near the question, saved once: (id, time in ms, magnitude, latitude, longitude).
EVENTS = [
    ('usp000hnfb', 1287866309050, '5.1', 63.486, -23.799),
]
EXPECTED = answer("Reykjavik", 2010, "5.0", 100, EVENTS)


def check(run):
    return check_answer(run, EXPECTED)
