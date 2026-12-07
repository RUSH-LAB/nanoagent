"""Write a case's files and judge it against every plausible mistake (v2: grams, units, pantry, whole batches, garnishes)."""

import copy
import csv
import json
import sys
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

TASK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TASK / "verifiers"))
sys.path.insert(0, str(Path(__file__).parent))
import meals  # noqa: E402
from library import COMPONENTS, DISHES, GARNISHES, INGREDIENTS, WEIGHTS  # noqa: E402

TMP = Path(__file__).parent / "mut2"
OVERLOOKABLE = {"vegetarian": ["animal_rennet", "gelatin"], "vegan": ["honey"], "pescatarian": ["gelatin"], "nut-free": ["peanut"]}


def per100(row):
    """The row's nutrition and cost per 100 g."""
    name, unit, per = row[0], row[1], row[2]
    grams = per if unit == "g" else per * WEIGHTS[(name, unit)]
    values = [Fraction(str(v)) * 100 / Fraction(str(grams)) for v in row[3:10]]
    out = [round(float(v)) if i == 0 else round(float(v), 1) for i, v in enumerate(values[:6])]
    out.append(round(float(values[6]), 1))
    return [int(v) if float(v) == int(v) else v for v in out]


def recipes_for(names, ratings, garnish=True):
    needed, stack = set(), [item["item"] for name in names for item in DISHES[name][1] if item["unit"] == "serving"]
    while stack:
        name = stack.pop()
        if name not in needed:
            needed.add(name)
            stack += [item["item"] for item in COMPONENTS[name][1] if item["unit"] == "serving"]
    recipes = []
    for name in names:
        meals_, items = DISHES[name]
        items = list(items) + ([dict(GARNISHES[name], optional=True)] if garnish and name in GARNISHES else [])
        recipes.append({"name": name, "kind": "dish", "meals": meals_, "rating": ratings[name], "ingredients": items})
    for name in COMPONENTS:
        if name in needed:
            makes, items = COMPONENTS[name]
            recipes.append({"name": name, "kind": "component", "makes": makes, "ingredients": items})
    return recipes


def write(folder, case):
    """case: {"names", "ratings", "pantry": {ingredient: grams}}, optionally "recipes" to override."""
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "ingredients.csv", "w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle)
        out.writerow(["name", *meals.NUTRIENTS, "cost_cents", "tags"])
        for row in INGREDIENTS:
            out.writerow([row[0], *per100(row), row[10]])
    with open(folder / "units.csv", "w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle)
        out.writerow(["ingredient", "unit", "grams"])
        for (name, unit), grams in WEIGHTS.items():
            out.writerow([name, unit, case.get("weights", {}).get(f"{name}|{unit}", grams)])
    with open(folder / "pantry.csv", "w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle)
        out.writerow(["ingredient", "on_hand_g"])
        for row in INGREDIENTS:
            if row[0] in case["pantry"]:
                out.writerow([row[0], case["pantry"][row[0]]])
    recipes = case.get("recipes") or recipes_for(case["names"], case["ratings"])
    (folder / "recipes.json").write_text(json.dumps(recipes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


class TopKitchen(meals.Kitchen):
    """Tags only from the dish's own ingredients, not its components'."""

    def serving(self, name):
        facts = super().serving(name)
        facts["tags"] = set().union(*(self.ingredients[i]["tags"] for i in self.grams[name])) if self.grams[name] else set()
        return facts


class UndividedKitchen(meals.Kitchen):
    """A component's serving is its whole batch."""

    def serving(self, name):
        facts = super().serving(name)
        if self.recipes[name]["kind"] == "component":
            facts = {k: (v * self.recipes[name]["makes"] if k != "tags" else v) for k, v in facts.items()}
        return facts


class FractionalKitchen(meals.Kitchen):
    """Components made in exactly the servings needed, not whole batches."""

    def taken(self, plan):
        grams, needed = {}, {}
        for dish, count in plan.items():
            for ingredient, amount in self.grams[dish].items():
                grams[ingredient] = grams.get(ingredient, 0) + count * amount
            for component, servings in self.uses[dish].items():
                needed[component] = needed.get(component, 0) + count * servings
        for component in self.order:
            if needed.get(component):
                batches = Fraction(needed[component]) / self.recipes[component]["makes"]
                for ingredient, amount in self.grams[component].items():
                    grams[ingredient] = grams.get(ingredient, 0) + batches * amount
                for inner, servings in self.uses[component].items():
                    needed[inner] = needed.get(inner, 0) + batches * servings
        return grams


class NestedKitchen(meals.Kitchen):
    """A component used inside another component counts its whole batch per serving."""

    def serving(self, name):
        recipe = self.recipes[name]
        facts = {"tags": set(), **{n: Fraction(0) for n in meals.NUTRIENTS}}
        for ingredient, grams in self.grams[name].items():
            facts["tags"] |= self.ingredients[ingredient]["tags"]
            for n in meals.NUTRIENTS:
                facts[n] += grams * self.ingredients[ingredient][n] / 100
        for component, servings in self.uses[name].items():
            inner = self.serving(component)
            whole = self.recipes[component]["makes"] if recipe["kind"] == "component" else 1
            facts["tags"] |= inner["tags"]
            for n in meals.NUTRIENTS:
                facts[n] += servings * inner[n] * whole
        makes = recipe["makes"] if recipe["kind"] == "component" else 1
        return {"tags": facts["tags"], **{n: facts[n] / makes for n in meals.NUTRIENTS}}


class PerDishKitchen(meals.Kitchen):
    """Each dish cooks its own batches of components."""

    def taken(self, plan):
        grams = {}
        for dish, count in plan.items():
            for ingredient, amount in super().taken({dish: count}).items():
                grams[ingredient] = grams.get(ingredient, 0) + amount
        return grams


class OpenPantry(meals.Kitchen):
    def fits(self, grams):
        return True


def solve(kitchen, goals, excluded=None, score_mode="distinct", ignore_meal=False, max_dishes=None, max_servings=None, ones=False, drop=None):
    """(optimal plans, score-optimal plans), each plan a frozenset of (dish, servings)."""
    excluded = set().union(*(meals.EXCLUDES[d] for d in goals["diet"])) if excluded is None else excluded
    max_dishes = max_dishes or goals["max_dishes"]
    most = max_servings or goals["max_servings_per_dish"]
    menu = {n: kitchen.serving(n) for n, r in kitchen.recipes.items() if r["kind"] == "dish"}
    allowed = [n for n, d in menu.items() if (ignore_meal or goals["meal"] in kitchen.recipes[n]["meals"]) and not d["tags"] & excluded and kitchen.fits(kitchen.taken({n: 1}))]
    bounds = [(k, side, Fraction(str(v))) for k, sides in goals["nutrients"].items() for side, v in sides.items() if (k, side) != drop]
    rating = {n: kitchen.recipes[n]["rating"] for n in allowed}
    candidates = []
    for size in range(1, max_dishes + 1):
        for group in combinations(allowed, size):
            top = sum(rating[n] for n in group) * (most if score_mode == "servings" else 1)
            candidates.append((top, group))
    candidates.sort(key=lambda c: -c[0])
    found, best_score = [], None
    for top, group in candidates:
        if best_score is not None and top < best_score:
            break
        grid = [(1,) * len(group)] if ones else product(range(1, most + 1), repeat=len(group))
        for servings in grid:
            score = sum(rating[n] * (c if score_mode == "servings" else 1) for n, c in zip(group, servings))
            if best_score is not None and score < best_score:
                continue
            totals = {k: sum(c * menu[n][k] for n, c in zip(group, servings)) for k, _, _ in bounds}
            if not all(totals[k] >= v if side == "min" else totals[k] <= v for k, side, v in bounds):
                continue
            grams = kitchen.taken(dict(zip(group, servings)))
            if not kitchen.fits(grams):
                continue
            if best_score is None or score > best_score:
                best_score, found = score, []
            found.append((kitchen.cost(grams), frozenset(zip(group, servings))))
    if not found:
        return set(), set()
    cheap = min(f[0] for f in found)
    return {f[1] for f in found if f[0] == cheap}, {f[1] for f in found}


def mutants(folder, goals, case):
    kitchen = meals.Kitchen(folder)
    expected, score_optimal = solve(kitchen, goals)
    out = {"cost tie-break ignored": score_optimal}
    out["components' ingredients unchecked"] = solve(TopKitchen(folder), goals)[0]
    out["component batch not divided"] = solve(UndividedKitchen(folder), goals)[0]
    out["fractional batches"] = solve(FractionalKitchen(folder), goals)[0]
    out["pantry ignored"] = solve(OpenPantry(folder), goals)[0]
    out["nested batch not divided"] = solve(NestedKitchen(folder), goals)[0]
    out["batches per dish"] = solve(PerDishKitchen(folder), goals)[0]
    stripped = copy.deepcopy(case)
    stripped["recipes"] = [dict(r, ingredients=[{k: v for k, v in i.items() if k != "optional"} for i in r["ingredients"]]) for r in recipes_for(case["names"], case["ratings"])]
    write(TMP / folder.name / "optional", stripped)
    out["optional garnish counted"] = solve(meals.Kitchen(TMP / folder.name / "optional"), goals)[0]
    ml = dict(case, weights={f"{n}|{u}": 1 for (n, u) in WEIGHTS if u == "ml"})
    write(TMP / folder.name / "ml", ml)
    out["ml taken as grams"] = solve(meals.Kitchen(TMP / folder.name / "ml"), goals)[0]
    for diet in goals["diet"]:
        for tag in OVERLOOKABLE.get(diet, []):
            out[f"{diet} without {tag}"] = solve(kitchen, goals, excluded=set().union(*(meals.EXCLUDES[d] - ({tag} if d == diet else set()) for d in goals["diet"])))[0]
    out["rating times servings"] = solve(kitchen, goals, score_mode="servings")[0]
    out["meal ignored"] = solve(kitchen, goals, ignore_meal=True)[0]
    out["one more dish"] = solve(kitchen, goals, max_dishes=goals["max_dishes"] + 1)[0]
    out["one more serving"] = solve(kitchen, goals, max_servings=goals["max_servings_per_dish"] + 1)[0]
    if goals["max_dishes"] > 1:
        out["one fewer dish"] = solve(kitchen, goals, max_dishes=goals["max_dishes"] - 1)[0]
    out["one serving each"] = solve(kitchen, goals, ones=True)[0]
    for k, sides in goals["nutrients"].items():
        for side in sides:
            out[f"{side} {k} dropped"] = solve(kitchen, goals, drop=(k, side))[0]
    return expected, out


def degenerate(expected, out, allow=()):
    bad = []
    for name, plans in out.items():
        if name in allow:
            continue
        if name == "cost tie-break ignored":
            if not expected or plans == expected:
                bad.append(name)
        elif plans & expected or (not plans and not expected):
            bad.append(name)
    return bad
