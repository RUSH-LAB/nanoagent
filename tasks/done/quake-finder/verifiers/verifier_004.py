"""Use case 004 of quake-finder: magnitude 5.0+ within 200 km of Jakarta, local year 2017."""

from found import answer, check_answer

# The USGS catalog events near the question, saved once: (id, time in ms, magnitude, latitude, longitude).
EVENTS = [
    ('us10007twu', 1484736703940, '4.9', -6.8572, 105.466),
    ('us20008iff', 1486542858360, '5', -7.5557, 106.9498),
    ('us20008k1a', 1487184818570, '5', -7.5161, 107.3878),
    ('us1000888j', 1489163594990, '4.9', -7.2234, 105.2828),
    ('us100088sg', 1489459868370, '4.9', -7.7564, 106.5851),
    ('us10008k20', 1492970473310, '5.2', -7.7404, 108.0192),
    ('us10008kca', 1493069340490, '5', -6.0171, 105.3705),
    ('us1000989m', 1499554111650, '5.2', -7.4094, 105.9824),
    ('us2000ae1c', 1504323142220, '5', -6.0389, 104.9644),
    ('us2000aufz', 1506363043200, '5.1', -5.9298, 106.3876),
    ('us2000c35s', 1513045390090, '5', -7.1269, 107.0917),
    ('us2000c4v8', 1513356478230, '6.5', -7.4921, 108.1743),
    ('us2000c551', 1513383750840, '5.2', -7.8842, 106.8195),
]
EXPECTED = answer("Jakarta", 2017, "5.0", 200, EVENTS)


def check(run):
    return check_answer(run, EXPECTED)
