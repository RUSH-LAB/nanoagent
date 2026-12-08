"""Use case 009 of quake-finder: magnitude 5.0+ within 100 km of Reykjavik, local year 2021."""

from found import answer, check_answer

# The USGS catalog events near the question, saved once: (id, time in ms, magnitude, latitude, longitude).
EVENTS = [
    ('us6000dkmk', 1614161159124, '5.6', 63.949, -22.2851),
    ('us7000de48', 1614413266777, '5.2', 64.044, -22.1455),
    ('us7000del6', 1614616548645, '4.9', 64.0671, -22.1133),
    ('us7000dgpz', 1615082488903, '5.3', 64.0185, -22.1748),
    ('us7000dhle', 1615346080216, '5.1', 64.0363, -22.1554),
    ('us7000djaw', 1615731326689, '5.3', 64.039, -22.138),
    ('us7000ft83', 1636636901885, '5', 63.9684, -19.7119),
]
EXPECTED = answer("Reykjavik", 2021, "5.0", 100, EVENTS)


def check(run):
    return check_answer(run, EXPECTED)
