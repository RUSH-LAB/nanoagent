"""What every meal-suggestion verifier checks: the final reply's last <answer> block holds one "Dish: servings" line
per dish of an optimal meal, in any order, or only "No plan", as SKILL.md states. The optimal meals come from
optimal_plans, which follows SKILL.md's rules exactly, in whole numbers (Fractions scaled to integers); EXPECTED is
the first of them, and any of them is right."""

import csv
import json
import math
import re
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

NUTRIENTS = ["kcal", "protein_g", "carbs_g", "fat_g", "fiber_g", "sodium_mg"]
EXCLUDES = {
    "vegetarian": {"meat", "poultry", "fish", "shellfish", "gelatin", "animal_rennet"},
    "vegan": {"meat", "poultry", "fish", "shellfish", "gelatin", "animal_rennet", "dairy", "egg", "honey"},
    "pescatarian": {"meat", "poultry", "gelatin"},
    "dairy-free": {"dairy"},
    "egg-free": {"egg"},
    "gluten-free": {"gluten"},
    "nut-free": {"tree_nut", "peanut"},
    "soy-free": {"soy"},
    "sesame-free": {"sesame"},
}
CASES = Path(__file__).resolve().parent.parent / "use-cases"


def dishes(folder):
    """Every dish of folder's recipes.json: {name: {"meals", "rating", "tags", "cost", nutrient: per serving}},
    exact, with the tags of every ingredient at any depth of its components."""
    ingredients = {}
    with open(folder / "ingredients.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            ingredients[row["name"]] = {
                "unit": row["unit"],
                "per": Fraction(row["per"]),
                "tags": set(row["tags"].split()),
                "cost": Fraction(row["cost_cents"]),
                **{nutrient: Fraction(row[nutrient]) for nutrient in NUTRIENTS},
            }
    recipes = {recipe["name"]: recipe for recipe in json.loads((folder / "recipes.json").read_text(encoding="utf-8"))}

    def serving(name):
        """Tags, cost and nutrients of one serving of the recipe name."""
        recipe = recipes[name]
        facts = {"tags": set(), "cost": Fraction(0), **{nutrient: Fraction(0) for nutrient in NUTRIENTS}}
        for item in recipe["ingredients"]:
            amount = Fraction(str(item["amount"]))
            if item["item"] in ingredients:
                source = ingredients[item["item"]]
                if item["unit"] != source["unit"]:
                    raise ValueError(f"{name}: {item['item']} is in {item['unit']}, its nutrition in {source['unit']}")
                share = amount / source["per"]
            else:
                if item["unit"] != "serving" or recipes[item["item"]]["kind"] != "component":
                    raise ValueError(f"{name}: {item['item']} is used as {item['unit']}, not a serving of a component")
                source, share = serving(item["item"]), amount
            facts["tags"] |= source["tags"]
            for key in ["cost", *NUTRIENTS]:
                facts[key] += share * source[key]
        makes = recipe["makes"] if recipe["kind"] == "component" else 1
        return {"tags": facts["tags"], **{key: facts[key] / makes for key in ["cost", *NUTRIENTS]}}

    return {name: {"meals": recipe["meals"], "rating": recipe["rating"], **serving(name)} for name, recipe in recipes.items() if recipe["kind"] == "dish"}


def optimal_plans(menu, goals):
    """Every optimal meal for goals among menu's dishes, each its answer lines ("Dish: servings", in name order), in
    order; empty if none qualifies. Optimal: the highest sum of the served dishes' ratings, then the lowest cost."""
    excluded = set().union(*(EXCLUDES[diet] for diet in goals["diet"]))
    allowed = [name for name, dish in menu.items() if goals["meal"] in dish["meals"] and not dish["tags"] & excluded]
    keys = ["cost", *goals["nutrients"]]
    scale = {key: math.lcm(*(menu[name][key].denominator for name in allowed), 1) for key in keys}
    value = {name: {key: int(menu[name][key] * scale[key]) for key in keys} for name in allowed}
    bounds = [(key, side, Fraction(str(limit)) * scale[key]) for key, sides in goals["nutrients"].items() for side, limit in sides.items()]
    most = goals["max_servings_per_dish"]
    groups = {}
    for size in range(1, goals["max_dishes"] + 1):
        for group in combinations(allowed, size):
            groups.setdefault(sum(menu[name]["rating"] for name in group), []).append(group)
    for score in sorted(groups, reverse=True):
        best, plans = None, []
        for group in groups[score]:
            if any(sum(value[name][key] * (most if side == "min" else 1) for name in group) < limit if side == "min" else sum(value[name][key] for name in group) > limit for key, side, limit in bounds):
                continue
            for servings in product(range(1, most + 1), repeat=len(group)):
                totals = {key: sum(count * value[name][key] for name, count in zip(group, servings)) for key in keys}
                if all(totals[key] >= limit if side == "min" else totals[key] <= limit for key, side, limit in bounds):
                    if best is None or totals["cost"] < best:
                        best, plans = totals["cost"], []
                    if totals["cost"] == best:
                        plans.append(sorted(f"{name}: {count}" for name, count in zip(group, servings)))
        if plans:
            return sorted(plans)
    return []


def answer(plans):
    """The answer's lines SKILL.md asks for: the first optimal meal's, or only "No plan"."""
    return plans[0] if plans else ["No plan"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_plan(run, plans):
    """Whether the answer is one of the optimal plans, its lines in any order, or only "No plan" when there is none."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if not plans:
        right = lines == ["No plan"]
        return {"correct": right, "reason": "no meal meets every rule, and the answer says so" if right else f"no meal meets every rule, so the answer is only 'No plan', not {lines!r}"}
    if lines == ["No plan"]:
        return {"correct": False, "reason": f"the answer is 'No plan', but {'; '.join(plans[0])} is optimal"}
    given = {}
    for line in lines:
        found = re.fullmatch(r"(.+?)\s*:\s*(\d+)", line)
        if not found:
            return {"correct": False, "reason": f"the answer line {line!r} is not 'Dish: servings'"}
        if found[1] in given:
            return {"correct": False, "reason": f"the answer names {found[1]!r} twice"}
        given[found[1]] = int(found[2])
    plan = sorted(f"{name}: {count}" for name, count in given.items())
    if plan in plans:
        return {"correct": True, "reason": "the answer is an optimal meal"}
    return {"correct": False, "reason": f"the answer {'; '.join(plan)} is not optimal; the optimal meal is " + " or ".join("; ".join(option) for option in plans)}
