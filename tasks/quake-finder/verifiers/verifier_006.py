"""Use case 006 of quake-finder: magnitude 6.0+ within 200 km of Taipei, local year 1999."""

from found import answer, check_answer

# The USGS catalog events near the question, saved once: (id, time in ms, magnitude, latitude, longitude).
EVENTS = [
    ('usp000937r', 919691340810, '5.9', 24.115, 122.646),
    ('usp0009eq0', 937849638490, '7.7', 23.772, 120.982),
    ('usp0009eq2', 937850236090, '6.1', 23.785, 121.202),
    ('usp0009eq5', 937850624290, '6.3', 23.57, 121.299),
    ('usp0009eq6', 937851113650, '6.1', 23.746, 121.189),
    ('usp0009eq7', 937851378510, '6.2', 23.756, 121.246),
    ('usp0009erf', 937864002870, '6.4', 23.39, 120.964),
    ('usp0009euk', 937959279150, '6.4', 23.729, 121.167),
    ('usp0009f1e', 938303568660, '6.5', 23.738, 121.158),
    ('usp0009gd0', 940558738560, '5.9', 23.445, 120.506),
    ('usp0009gyc', 941478780120, '6.3', 23.378, 121.52),
]
EXPECTED = answer("Taipei", 1999, "6.0", 200, EVENTS)


def check(run):
    return check_answer(run, EXPECTED)
