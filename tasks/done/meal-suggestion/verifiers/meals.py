"""What every meal-suggestion verifier checks: the final reply's last <answer> block holds one "Dish: servings" line
per dish of an optimal meal, in any order, or only "No plan", as SKILL.md states. The optimal meals come from
optimal_plans, which follows SKILL.md's rules exactly, in exact fractions; EXPECTED is the first of them, and any
of them is right."""

import csv
import json
import math
import re
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

# The food sheet's column, per 100 g, for each nutrient.
COLUMNS = {"kcal": "Calories", "protein_g": "Protein (g)", "carbs_g": "Carbs (g)", "fat_g": "Fat (g)", "fiber_g": "Fibre (g)", "sodium_mg": "Sodium (mg)"}
NUTRIENTS = list(COLUMNS)
EXCLUDES = {
    "vegetarian": {"meat", "poultry", "fish", "shellfish", "gelatine", "animal rennet"},
    "vegan": {"meat", "poultry", "fish", "shellfish", "gelatine", "animal rennet", "dairy", "egg", "honey"},
    "pescatarian": {"meat", "poultry", "gelatine"},
    "dairy-free": {"dairy"},
    "egg-free": {"egg"},
    "gluten-free": {"gluten"},
    "nut-free": {"tree nuts", "peanuts"},
    "soy-free": {"soy"},
    "sesame-free": {"sesame"},
}
CASES = Path(__file__).resolve().parent.parent / "use-cases"


def rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


UNITS = {"g": "g", "ml": "ml", "tbsp": "tbsp", "piece": "piece", "pieces": "piece", "slice": "slice", "slices": "slice", "clove": "clove", "cloves": "clove", "serving": "serving", "servings": "serving"}
# The pantry list's units: grams, millilitres, or a count of pieces or slices.
PANTRY_UNITS = {"g": ("g", 1), "kg": ("g", 1000), "ml": ("ml", 1), "litre": ("ml", 1000), "litres": ("ml", 1000), "piece": ("piece", 1), "pieces": ("piece", 1), "slice": ("slice", 1), "slices": ("slice", 1)}


def number(text):
    """An amount as the recipe book writes it: 50, 13.5 or ½."""
    return Fraction(1, 2) if text == "½" else Fraction(text)


def recipe_book(path):
    """recipes.md as a list of recipes: name, kind, meals and rating (a dish) or makes (a component), and ingredients."""
    recipes = []
    for block in path.read_text(encoding="utf-8").split("\n## ")[1:]:
        lines = [line.strip() for line in block.strip().splitlines() if line.strip()]
        recipe = {"name": lines[0], "ingredients": []}
        dish = re.fullmatch(r"(.+)\. Rating: (\d) out of 5", lines[1])
        component = re.fullmatch(r"Makes (\d+) servings, used in other recipes\.", lines[1])
        if dish:
            recipe.update(kind="dish", meals=re.split(r", | or ", dish[1].lower()), rating=int(dish[2]))
        elif component:
            recipe.update(kind="component", makes=int(component[1]))
        else:
            raise ValueError(f"recipe {lines[0]!r} has neither meals and a rating nor a batch size: {lines[1]!r}")
        for line in lines[3:]:
            found = re.fullmatch(r"- (.+): ([\d.½]+) (\w+)( \(optional garnish\))?", line)
            if not found:
                raise ValueError(f"recipe {lines[0]!r} has an unreadable ingredient line {line!r}")
            recipe["ingredients"].append({"item": found[1], "amount": number(found[2]), "unit": UNITS[found[3]], "optional": bool(found[4])})
        recipes.append(recipe)
    return recipes


class Kitchen:
    """A case's files: what one serving of each dish holds and what a meal takes from the pantry."""

    def __init__(self, folder):
        self.ingredients, self.weights = {}, {}
        for row in rows(folder / "food-sheet.csv"):
            price = re.fullmatch(r"£(\d+\.\d\d)", row["Price per kg"])[1]
            tags = {tag.strip() for tag in row["Contains"].split(",") if tag.strip()}
            # cost: pence per 100 g, which is pounds per kg times 10.
            self.ingredients[row["Food"]] = {"tags": tags, "cost": Fraction(price) * 10, **{nutrient: Fraction(row[column]) for nutrient, column in COLUMNS.items()}}
            if row["Household measure"]:
                count, unit, grams = re.fullmatch(r"([\d.]+) (\w+) = ([\d.]+) g", row["Household measure"]).groups()
                self.weights[(row["Food"], unit)] = Fraction(grams) / Fraction(count)
        self.pantry = {}
        for line in (folder / "pantry.txt").read_text(encoding="utf-8").splitlines()[1:]:
            if not line.strip():
                continue
            found = re.fullmatch(r"(.+): ([\d.]+) (\w+)", line.strip())
            if not found:
                raise ValueError(f"the pantry list has an unreadable line {line!r}")
            unit, factor = PANTRY_UNITS[found[3]]
            self.pantry[found[1]] = self.to_grams(found[1], Fraction(found[2]) * factor, unit)
        self.recipes = {recipe["name"]: recipe for recipe in recipe_book(folder / "recipes.md")}
        # Per serving of a dish, or per batch of a component: the grams of each ingredient and the servings of each
        # component it uses, leaving out optional ingredients.
        self.grams, self.uses = {}, {}
        for name, recipe in self.recipes.items():
            self.grams[name], self.uses[name] = {}, {}
            for item in recipe["ingredients"]:
                if item["optional"]:
                    continue
                amount = item["amount"]
                if item["unit"] == "serving":
                    if self.recipes[item["item"]]["kind"] != "component":
                        raise ValueError(f"{name} uses a serving of {item['item']}, which is no component")
                    self.uses[name][item["item"]] = self.uses[name].get(item["item"], 0) + amount
                else:
                    grams = self.to_grams(item["item"], amount, item["unit"])
                    self.grams[name][item["item"]] = self.grams[name].get(item["item"], 0) + grams
        # Components ordered so that each comes before every component it uses.
        self.order = []

        def visit(name):
            if name not in self.order:
                for user in self.recipes:
                    if name in self.uses[user] and self.recipes[user]["kind"] == "component":
                        visit(user)
                self.order.append(name)

        for name, recipe in self.recipes.items():
            if recipe["kind"] == "component":
                visit(name)

    def to_grams(self, ingredient, amount, unit):
        """amount of ingredient in unit (g, ml, tbsp, piece, slice or clove) in grams, through its household measure."""
        return amount if unit == "g" else amount * self.weights[(ingredient, unit)]

    def serving(self, name):
        """Tags and nutrients of one eaten serving of the recipe name (a component's: its batch divided by makes)."""
        recipe = self.recipes[name]
        facts = {"tags": set(), **{nutrient: Fraction(0) for nutrient in NUTRIENTS}}
        for ingredient, grams in self.grams[name].items():
            facts["tags"] |= self.ingredients[ingredient]["tags"]
            for nutrient in NUTRIENTS:
                facts[nutrient] += grams * self.ingredients[ingredient][nutrient] / 100
        for component, servings in self.uses[name].items():
            inner = self.serving(component)
            facts["tags"] |= inner["tags"]
            for nutrient in NUTRIENTS:
                facts[nutrient] += servings * inner[nutrient]
        makes = recipe["makes"] if recipe["kind"] == "component" else 1
        return {"tags": facts["tags"], **{nutrient: facts[nutrient] / makes for nutrient in NUTRIENTS}}

    def taken(self, plan):
        """The grams of each ingredient a meal ({dish: servings}) takes, making each component in whole batches."""
        grams, needed = {}, {}
        for dish, count in plan.items():
            for ingredient, amount in self.grams[dish].items():
                grams[ingredient] = grams.get(ingredient, 0) + count * amount
            for component, servings in self.uses[dish].items():
                needed[component] = needed.get(component, 0) + count * servings
        for component in self.order:
            if needed.get(component):
                batches = math.ceil(needed[component] / self.recipes[component]["makes"])
                for ingredient, amount in self.grams[component].items():
                    grams[ingredient] = grams.get(ingredient, 0) + batches * amount
                for inner, servings in self.uses[component].items():
                    needed[inner] = needed.get(inner, 0) + batches * servings
        return grams

    def fits(self, grams):
        return all(amount <= self.pantry.get(ingredient, 0) for ingredient, amount in grams.items())

    def cost(self, grams):
        return sum(amount * self.ingredients[ingredient]["cost"] / 100 for ingredient, amount in grams.items())


def optimal_plans(kitchen, goals):
    """Every optimal meal for goals, each its answer lines ("Dish: servings", in name order), in order; empty if none
    qualifies. Optimal: the highest sum of the served dishes' ratings, then the lowest cost."""
    excluded = set().union(*(EXCLUDES[diet] for diet in goals["diet"]))
    menu = {name: kitchen.serving(name) for name, recipe in kitchen.recipes.items() if recipe["kind"] == "dish"}
    # A dish one serving of which the pantry cannot make is in no meal, since a meal takes at least that.
    allowed = [name for name, dish in menu.items() if goals["meal"] in kitchen.recipes[name]["meals"] and not dish["tags"] & excluded and kitchen.fits(kitchen.taken({name: 1}))]
    bounds = [(key, side, Fraction(limit)) for key, sides in goals["nutrients"].items() for side, limit in sides.items()]
    most = goals["max_servings_per_dish"]
    groups = {}
    for size in range(1, goals["max_dishes"] + 1):
        for group in combinations(allowed, size):
            groups.setdefault(sum(kitchen.recipes[name]["rating"] for name in group), []).append(group)
    for score in sorted(groups, reverse=True):
        best, plans = None, []
        for group in groups[score]:
            for servings in product(range(1, most + 1), repeat=len(group)):
                totals = {key: sum(count * menu[name][key] for name, count in zip(group, servings)) for key, _, _ in bounds}
                if not all(totals[key] >= limit if side == "min" else totals[key] <= limit for key, side, limit in bounds):
                    continue
                grams = kitchen.taken(dict(zip(group, servings)))
                if not kitchen.fits(grams):
                    continue
                cost = kitchen.cost(grams)
                if best is None or cost < best:
                    best, plans = cost, []
                if cost == best:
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
