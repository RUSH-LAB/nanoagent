"""Use case 002 of quake-finder: magnitude 6.0+ within 300 km of Kathmandu, local year 2015."""

from found import answer, check_answer

# The USGS catalog events near the question, saved once: (id, time in ms, magnitude, latitude, longitude).
EVENTS = [
    ('us20002926', 1429942285950, '7.8', 28.2305, 84.7314),
    ('us20002bi4', 1429942522910, '6.1', 27.6285, 85.5398),
    ('us2000292y', 1429944321320, '6.6', 28.2244, 84.8216),
    ('us200029bt', 1430032150670, '6.7', 27.7711, 86.0173),
    ('us20002ejl', 1431414319730, '7.3', 27.8087, 86.0655),
    ('us20002ek5', 1431416214490, '6.3', 27.625, 86.1617),
]
EXPECTED = answer("Kathmandu", 2015, "6.0", 300, EVENTS)


def check(run):
    return check_answer(run, EXPECTED)
