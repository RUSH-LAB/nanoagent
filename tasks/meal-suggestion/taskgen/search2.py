"""Hill-climb ratings, bounds and pantry per case until no mutant reaches the expected answer."""
import json
import math
import random
import sys
import time
from pathlib import Path

from gen2 import DISHES, degenerate, meals, mutants, solve, write

case_id, seed = sys.argv[1], int(sys.argv[2])
spec = json.load(open("specs2.json"))[case_id]
rng = random.Random(int(case_id) * 7919 + seed)
names = [n for n in DISHES if n not in spec.get("omit", [])]
folder = Path(__file__).parent / "work2" / f"{case_id}_{seed}"
choices = spec.get("rating_choices", [1, 2, 3, 4, 5])
FACTORS = spec.get("pantry_factors", [0, 1, 1.5, 2, 3, 4, 6, 10, 10, 10])
start = time.time()

# The most grams of each ingredient one serving of any dish takes, whole batches included.
probe = {"names": names, "ratings": {n: 1 for n in names}, "pantry": {}}
write(folder, probe)
k = meals.Kitchen(folder)
maxuse = {}
for n in names:
    for ing, g in k.taken({n: 1}).items():
        maxuse[ing] = max(maxuse.get(ing, 0), g)
used = sorted(maxuse)


def amount(ing):
    f = rng.choice(FACTORS)
    return int(math.ceil(float(maxuse[ing]) * f / 10) * 10)


def goals_fresh():
    g = {key: spec[key] for key in ["meal", "diet", "max_dishes", "max_servings_per_dish"]}
    g["nutrients"] = {}
    for key, sides in spec["bounds"].items():
        for side, vals in sides.items():
            v = rng.choice(vals)
            if v is not None:
                g["nutrients"].setdefault(key, {})[side] = v
    return g


def evaluate(case, goals):
    write(folder, case)
    exp, _ = solve(meals.Kitchen(folder), goals)
    if bool(exp) == spec.get("infeasible", False):
        return None
    expected, out = mutants(folder, goals, case)
    return degenerate(expected, out, spec.get("allow", []))


current, best = None, None
for attempt in range(int(spec.get("tries", 20000))):
    if current is None or rng.random() < 0.02:
        ratings = {n: rng.choice(choices) for n in names}
        ratings.update(spec.get("ratings", {}))
        case = {"names": names, "ratings": ratings, "pantry": {i: amount(i) for i in used}}
        case["pantry"] = {i: a for i, a in case["pantry"].items() if a > 0}
        goals = goals_fresh()
        fresh = True
    else:
        case, goals = json.loads(json.dumps(current[0])), json.loads(json.dumps(current[1]))
        r = rng.random()
        if r < 0.4:
            for _ in range(rng.randint(1, 3)):
                n = rng.choice([n for n in names if n not in spec.get("ratings", {})])
                case["ratings"][n] = rng.choice(choices)
        elif r < 0.75:
            for _ in range(rng.randint(1, 3)):
                i = rng.choice(used)
                a = amount(i)
                if a:
                    case["pantry"][i] = a
                else:
                    case["pantry"].pop(i, None)
        else:
            key = rng.choice(list(spec["bounds"]))
            side = rng.choice(list(spec["bounds"][key]))
            v = rng.choice(spec["bounds"][key][side])
            if v is None:
                goals["nutrients"].get(key, {}).pop(side, None)
            else:
                goals["nutrients"].setdefault(key, {})[side] = v
            goals["nutrients"] = {a: b for a, b in goals["nutrients"].items() if b}
        fresh = False
    bad = evaluate(case, goals)
    if bad is None:
        continue
    if current is None or len(bad) <= len(current[2]) or (fresh and rng.random() < 0.1):
        current = (case, goals, bad)
    if best is None or len(bad) < best:
        best = len(bad)
        print(attempt, round(time.time() - start), bad, flush=True)
        json.dump({"case": case, "goals": goals, "bad": bad}, open(f"best2_{case_id}_{seed}.json", "w"), indent=1)
    if not bad:
        print(json.dumps(goals))
        break
