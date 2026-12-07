"""Writes meal-plan-grocery's files: the skill's units.csv (the submission's unit table), the verifier's copy of
the submission's recipes, each case's household recipe book (those recipes as the typed text a family keeps), and
the use cases, whose messages say what is in the pantry.

    python3 gen.py <repo root>
"""

import csv
import io
import json
import shutil
import sys
from fractions import Fraction
from pathlib import Path

REPO = Path(sys.argv[1])
DATA = REPO / "submissions/meal-plan-grocery/src/plugin/data"
T = REPO / "tasks/meal-plan-grocery"

out = io.StringIO()
writer = csv.writer(out, lineterminator="\n")
writer.writerow(["unit", "family", "factor"])
writer.writerows((row["unit"], row["family"], row["factor"]) for row in json.loads((DATA / "units.json").read_text()))
(T / "skill/plan-groceries/units.csv").write_text(out.getvalue(), encoding="utf-8")
shutil.copyfile(DATA / "recipes.json", T / "verifiers/recipes.json")

UNIT = {"cup": ("cup", "cups"), "tbsp": ("tbsp", "tbsp"), "tsp": ("tsp", "tsp"), "g": ("g", "g"), "ml": ("ml", "ml"),
        "l": ("litre", "litres"), "kg": ("kg", "kg"), "oz": ("oz", "oz"), "lb": ("lb", "lb")}


def amount(text):
    value = Fraction(text)
    whole, part = divmod(value, 1)
    return " ".join(p for p in (str(whole) if whole else "", f"{part.numerator}/{part.denominator}" if part else "") if p)


book = ["Our recipes", ""]
for recipe in json.loads((DATA / "recipes.json").read_text()):
    book += [f"{recipe['name'].title()} (serves {recipe['serves']})", "Ingredients:"]
    for line in recipe["lines"]:
        if line["unit"] == "count":
            book.append(f"- {line['ingredient']}, {amount(line['amount'])}")
        else:
            one, many = UNIT[line["unit"]]
            book.append(f"- {line['ingredient']}, {amount(line['amount'])} {one if Fraction(line['amount']) <= 1 else many}")
    book.append("")
BOOK = "\n".join(book).rstrip() + "\n"

PROMPTS = {
    "001": "This week I'm making pancakes for 6 on Saturday and an omelette just for me. I'd put tomato soup on the plan but nobody's home that night, so zero servings. In the pantry we've got half a litre of milk, 6 eggs, a teaspoon and a half of oil, 20 g of cheese, a 500 g bag of rice and 2 tomatoes. Our recipes are attached. What do I need to buy?",
    "002": "Meal plan: custard for 2, pancakes for 2 and one portion of lentil stew. We have a cup of milk, one stick of butter, a quarter kilo of lentils and 5 carrots at home. Can you make me the shopping list from our recipe book?",
    "003": "Batch cooking this weekend: lentil stew for 4 and tomato soup for 2. I already have 3 onions, a litre of stock, 200 g of lentils and 2 tablespoons of oil. Going by the recipes attached, what's left to buy?",
    "004": "Just omelettes for 2 and pancakes for 2 this week. We've got a dozen eggs, a litre of milk, 250 ml of oil, half a pound of cheese and a 1 kg bag of flour, so I think we have everything already. Can you check against our recipes?",
    "005": "We're doing omelettes for 3 people and a custard for 4. The fridge has 50 g of cheese, 2 cups of milk and 6 eggs, and there's 100 g of sugar in the cupboard. Recipes attached, what should go on the shopping list?",
}
for case, prompt in PROMPTS.items():
    folder = T / f"use-cases/files/{case}"
    for old in folder.glob("*.csv"):
        old.unlink()
    (folder / "recipes.txt").write_text(BOOK, encoding="utf-8")
    path = T / f"use-cases/{case}.json"
    data = json.loads(path.read_text())
    data["prompt"] = prompt
    data["files"] = {"recipes.txt": f"use-cases/files/{case}/recipes.txt"}
    path.write_text(json.dumps(data, indent=2) + "\n")
