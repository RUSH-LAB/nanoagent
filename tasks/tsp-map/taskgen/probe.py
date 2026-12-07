"""For each of the student's maps: the shortest tour by the student's rules, whether rounding legs vs the total or a
nearest-neighbour route from city 1 changes the answer, and how many shortest tours tie. Run from the repo root."""

import itertools
import math
import sys

sys.path.insert(0, "submissions/tsp-map/verifier")
from maps import MAPS  # noqa: E402
from tsp import shortest_tour, table, tour_length  # noqa: E402

for name, cities in MAPS.items():
    d = table(cities)
    n = len(cities)
    best, tour = shortest_tour(d)
    exact = [[math.dist(a, b) for b in cities] for a in cities]
    tours = [[1, *p] for p in itertools.permutations(range(2, n + 1))]
    ties = {tuple(t) for t in tours if tour_length(t, d) == best}
    ex_best = min(tours, key=lambda t: sum(exact[a - 1][b - 1] for a, b in zip(t, t[1:] + t[:1])))
    ex_len = sum(exact[a - 1][b - 1] for a, b in zip(ex_best, ex_best[1:] + ex_best[:1]))
    left, nn = set(range(2, n + 1)), [1]
    while left:
        nxt = min(left, key=lambda c: (d[nn[-1] - 1][c - 1], c))
        nn.append(nxt)
        left.remove(nxt)
    flags = []
    if round(ex_len) != best:
        flags.append(f"exact total rounds to {round(ex_len)}")
    if tour_length(ex_best, d) != best:
        flags.append("exact optimum not rounded optimum")
    if tour_length(nn, d) != best:
        flags.append(f"NN {tour_length(nn, d)}")
    if len(ties) > 2:
        flags.append(f"{len(ties) // 2} distinct ties")
    print(name, n, best, tour, "; ".join(flags))
