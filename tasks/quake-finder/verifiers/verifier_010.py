"""Use case 010 of quake-finder: magnitude 5.0+ within 300 km of Honolulu, local year 2006."""

from found import answer, check_answer

# The USGS catalog events near the question, saved once: (id, time in ms, magnitude, latitude, longitude).
EVENTS = [
    ('hv5532127', 1160932069200, '6.7', 19.877, -155.9346667),
    ('hv6000471', 1160932452050, '6', 20.1281667, -155.9835),
    ('hv5539979', 1164309610640, '5', 19.8871667, -155.976),
]
EXPECTED = answer("Honolulu", 2006, "5.0", 300, EVENTS)


def check(run):
    return check_answer(run, EXPECTED)
