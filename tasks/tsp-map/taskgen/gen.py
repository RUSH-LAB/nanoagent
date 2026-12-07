"""Writes tsp-map's five cases (use cases and verifiers; the places are told in the message, at the positions of the
student's maps) and prints each answer next to what its plausible misreadings give. Run from the repo root."""

import itertools
import json
import math
import sys
from pathlib import Path

TASK = Path("tasks/tsp-map")
sys.path.insert(0, str(TASK / "verifiers"))
from route import answer, table, tour_length  # noqa: E402

# case: (student map, what it tests, start, [(name, (east, north))], prompt)
CASES = {
    "001": ("map-17", "the nearest turbine first gives a longer loop, and the legs are rounded before adding", "Base",
            [("Base", (289, 27)), ("T1", (370, 47)), ("T2", (300, 93)), ("T3", (30, 157)), ("T4", (454, 247))],
            "Planning tomorrow's drone inspection at the wind farm. The drone takes off from the base, photographs "
            "turbines T1 to T4 and comes back to the base. On the site grid, in metres east and north of the gate, "
            "the base is at 289 east 27 north, T1 at 370 east 47 north, T2 at 300 east 93 north, T3 at 30 east 157 "
            "north and T4 at 454 east 247 north. What's the shortest loop, and how long is it?"),
    "002": ("map-41", "the student's trap: going to the nearest bin each time gives 672 m, the shortest is 622 m",
            "Packing station",
            [("Packing station", (215, 128)), ("A12", (281, 210)), ("B07", (399, 218)), ("C03", (190, 225)),
             ("D15", (268, 282)), ("E09", (350, 319))],
            "I pick orders on foot and I'm trying to stop wasting steps. I start and finish at the packing station. "
            "On our floor plan, measured in metres from the dock corner (first along the dock wall, then into the "
            "building), the packing station is at 215 and 128, bin A12 at 281 and 210, B07 at 399 and 218, C03 at "
            "190 and 225, D15 at 268 and 282 and E09 at 350 and 319. Which order should I walk them in, and how far "
            "is that?"),
    "003": ("map-40", "four shortest loops tie; any is right", "North gate",
            [("North gate", (240, 80)), ("West bed", (140, 180)), ("Fountain", (240, 180)), ("East bed", (340, 180)),
             ("South gate", (240, 280))],
            "quick one for the groundskeeping rota. starting at the north gate i check the west bed, the fountain, "
            "the east bed and the south gate and then go back to the north gate. in metres on the park plan the "
            "fountain is at 240, 180, the gates are 100 m due north and south of it, and the beds 100 m due west and "
            "east of it. shortest round?"),
    "004": ("map-08", "three stops: the nearest house first is 574 m, the shortest is 512 m, and the unrounded total "
            "would round to 511", "Office",
            [("Office", (99, 85)), ("Maple Street", (212, 171)), ("Oak Avenue", (106, 191)), ("Birch Lane", (186, 298))],
            "Saturday I'm walking between three open houses and back to the office. Using the town grid in metres, "
            "the office is at 99 east 85 north, the Maple Street house at 212 east 171 north, Oak Avenue at 106 "
            "east 191 north and Birch Lane at 186 east 298 north. What's the shortest way round?"),
    "005": ("map-27", "the start is given last, the nearest stake first is 714 m against 711 m, and the unrounded total would round to 710", "Truck",
            [("Stake 1", (361, 71)), ("Stake 2", (323, 200)), ("Stake 3", (427, 218)), ("Stake 4", (146, 224)),
             ("Truck", (202, 207))],
            "I have to check four survey stakes on the site today and I'd like the shortest walk. Site coordinates "
            "in metres, east then north: stake 1 at 361 and 71, stake 2 at 323 and 200, stake 3 at 427 and 218, "
            "stake 4 at 146 and 224. I'll leave from the truck, parked at 202 and 207, and come back to it. What "
            "order, and how far?"),
}
VERIFIER = '''"""Use case {case} of tsp-map: {what}."""

from route import answer, check_answer

# The places as the prompt states them, (name, (east, north)) in metres, and where the route starts.
PLACES = {places}
START = "{start}"
EXPECTED = answer(PLACES, START)


def check(run):
    return check_answer(run, PLACES, START)
'''

for case, (source, what, start, places, prompt) in CASES.items():
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    shown = "[\n" + "".join(f"    ({name!r}, {position}),\n" for name, position in places).replace("'", '"') + "]"
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, what=what, places=shown,
                                                                            start=start), encoding="utf-8")
    right = answer(places, start)
    d = table([p for _, p in places])
    n, s = len(places), [name for name, _ in places].index(start) + 1
    left, nn = set(range(1, n + 1)) - {s}, [s]
    while left:
        nn.append(min(left, key=lambda c: (d[nn[-1] - 1][c - 1], c)))
        left.remove(nn[-1])
    exact = min(sum(math.dist(places[a - 1][1], places[b - 1][1]) for a, b in zip(t, t[1:] + t[:1]))
                for t in ([s, *p] for p in itertools.permutations(set(range(1, n + 1)) - {s})))
    print(case, source, right, "| nearest first", tour_length(nn, d), "| unrounded", round(exact))
