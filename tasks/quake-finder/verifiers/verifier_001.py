"""Use case 001 of quake-finder: magnitude 5.0+ within 200 km of Tokyo, local year 1995."""

from found import answer, check_answer

# The USGS catalog events near the question, saved once: (id, time in ms, magnitude, latitude, longitude).
EVENTS = [
    ('usp0006qpb', 788907147750, '5.1', 35.82, 139.993),
    ('usp0006qzt', 789482078780, '4.9', 36.347, 139.892),
    ('usp0006r3k', 789674417800, '6', 35.88, 141.343),
    ('usp0006r8f', 789953380080, '5.1', 34.277, 139.095),
    ('usp0006ukb', 795911072120, '5.1', 35.998, 139.894),
    ('usp0006vht', 797664184800, '4.9', 36.4, 140.551),
    ('usp000701q', 804729201820, '5.3', 35.039, 139.393),
    ('usp000714b', 807042239980, '5.3', 35.765, 140.4),
    ('usp00074ns', 812983422610, '5.9', 34.072, 139.08),
    ('usp00074ny', 812988416690, '4.9', 34.05, 139.146),
    ('usp000794n', 819182366080, '5', 34.69, 140.895),
]
EXPECTED = answer("Tokyo", 1995, "5.0", 200, EVENTS)


def check(run):
    return check_answer(run, EXPECTED)
