"""Write a case's files into the task from a search result and check it: the verifier's solver, the mutants, float margins."""
import json
import sys
from fractions import Fraction
from itertools import combinations, product

from gen2 import TASK, degenerate, meals, mutants

case_id, source = sys.argv[1], sys.argv[2]
spec = json.load(open("specs2.json"))[case_id]
found = json.load(open(source))
folder = TASK / "use-cases/files" / case_id
for stale in folder.glob("*"):
    stale.unlink()
from gen2 import write  # noqa: E402

write(folder, found["case"])
goals = found["goals"]
if case_id in ("001", "002", "005"):
    (folder / "goals.json").write_text(json.dumps(goals, indent=2) + "\n", encoding="utf-8")
kitchen = meals.Kitchen(folder)
exact = meals.optimal_plans(kitchen, goals)
expected, out = mutants(folder, goals, found["case"])
assert sorted(sorted(f"{n}: {c}" for n, c in p) for p in expected) == exact, (expected, exact)
print("goals", json.dumps(goals))
print("expected", exact)
for name, plans in out.items():
    print(f"  {name}: {sorted(sorted(p) for p in plans)[:2]}")
print("degenerate:", degenerate(expected, out, spec.get("allow", [])))

# Float margins: no total within (0, 1e-6] of a limit, no two costs within (0, 1e-6] of each other.
excluded = set().union(*(meals.EXCLUDES[d] for d in goals["diet"]))
menu = {n: kitchen.serving(n) for n, r in kitchen.recipes.items() if r["kind"] == "dish"}
allowed = [n for n, d in menu.items() if goals["meal"] in kitchen.recipes[n]["meals"] and not d["tags"] & excluded]
close, costs = 0, []
for size in range(1, goals["max_dishes"] + 1):
    for group in combinations(allowed, size):
        for servings in product(range(1, goals["max_servings_per_dish"] + 1), repeat=size):
            for key, sides in goals["nutrients"].items():
                total = sum(c * menu[n][key] for n, c in zip(group, servings))
                for limit in sides.values():
                    if 0 < abs(total - Fraction(str(limit))) <= Fraction(1, 10**6):
                        close += 1
            grams = kitchen.taken(dict(zip(group, servings)))
            costs.append(kitchen.cost(grams))
            for ingredient, amount in grams.items():
                if 0 < abs(amount - kitchen.pantry.get(ingredient, 0)) <= Fraction(1, 10**6):
                    close += 1
costs = sorted(set(costs))
close += sum(1 for a, b in zip(costs, costs[1:]) if b - a <= Fraction(1, 10**6))
print("values within 1e-6 of each other:", close)
print("allowed by meal and diet:", len(allowed), "of", len(menu), "dishes")
