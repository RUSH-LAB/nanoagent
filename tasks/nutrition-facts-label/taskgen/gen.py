"""Writes nutrition-facts-label's ingredient sheets (from the student's data/ingredients.json, adapted from USDA SR
Legacy), recipes, use cases and verifiers, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import sys
from fractions import Fraction
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import label  # noqa: E402
import panel  # noqa: E402
from panel import FILES, answer, parse, recipe_file, sheet  # noqa: E402

DATA = json.loads((task.parent.parent / "submissions/nutrition-facts-label/src/plugin/data/ingredients.json").read_text())
NAMES = {"all_purpose_flour": "all-purpose flour", "whole_wheat_flour": "whole wheat flour", "garlic": "garlic clove"}
PLURALS = {"tomato": "tomatoes"}
COLUMNS = ["ingredient", *panel.NUTRIENTS, "cup_g", "tbsp_g", "tsp_g", "piece_g"]


def write_sheet(case, ids):
    with (FILES / case / "ingredients.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        for item in DATA["ingredients"]:
            if item["id"] in ids:
                values = [item["per_100g"]["calories_kcal" if key == "calories" else key] for key in panel.NUTRIENTS]
                writer.writerow([NAMES.get(item["id"], item["id"].replace("_", " ")), *values,
                                 *[item["portions"].get(unit, "") for unit in ("cup", "tbsp", "tsp", "piece")]])


def name_of(identifier):
    return NAMES.get(identifier, identifier.replace("_", " "))


# Each case: (title, servings, [(amount text, unit or "", ingredient id)], recipe file or None, prompt)
CASES = {
    "001": ("Silver dollar pancakes", 2, [("3/4", "cup", "all_purpose_flour"), ("1", "tbsp", "granulated_sugar"),
            ("1", "", "egg"), ("1/2", "cup", "whole_milk"), ("1", "tbsp", "butter_salted"), ("1", "tsp", "baking_powder")],
            "pancakes.txt",
            "I'm putting my silver dollar pancakes on the cafe menu and need the per-serving Nutrition Facts. The recipe"
            " is pancakes.txt and our ingredient sheet with the nutrient values is ingredients.csv."),
    "002": ("Banana oat cookies", 10, [("2", "", "banana"), ("1 1/2", "cups", "rolled_oats"),
            ("1/4", "cup", "peanut_butter"), ("2", "tbsp", "honey"), ("1/2", "cup", "chocolate_chips")],
            None,
            "Can you work out the Nutrition Facts for my banana oat cookies? It makes 10 big cookies, one cookie per serving."
            " The dough is 2 bananas, 1 1/2 cups rolled oats, 1/4 cup peanut butter, 2 tbsp honey and 1/2 cup chocolate"
            " chips. Our ingredient sheet with the nutrient values is attached."),
    "003": ("Weeknight chili", 6, [("1.5", "lb", "ground_beef"), ("1", "", "onion"), ("3", "", "garlic"),
            ("2", "", "tomato"), ("1", "tsp", "salt"), ("1", "tbsp", "olive_oil"), ("1", "cup", "water")],
            "chili.txt",
            "We sell our weeknight chili in tubs at the farmers market and the market now wants a Nutrition Facts panel."
            " The recipe and the ingredient nutrient data we use are attached."),
    "004": ("Lemon garlic dressing", 8, [("1/2", "cup", "olive_oil"), ("3", "tbsp", "lemon_juice"),
            ("1", "", "garlic"), ("1/2", "tsp", "salt"), ("1", "tsp", "honey"), ("1", "tbsp", "butter_unsalted")],
            "dressing.txt",
            "Could you make the Nutrition Facts for our house lemon garlic dressing? The recipe is in dressing.txt and the"
            " nutrient values are in ingredients.csv."),
    "005": ("Chocolate chip cookies", 24, [("2 1/4", "cups", "all_purpose_flour"), ("1", "tsp", "baking_soda"),
            ("1", "tsp", "salt"), ("1", "cup", "butter_unsalted"), ("3/4", "cup", "granulated_sugar"),
            ("3/4", "cup", "brown_sugar"), ("2", "", "egg"), ("1", "tsp", "vanilla_extract"),
            ("2", "cups", "chocolate_chips")],
            "cookies.txt",
            "Our chocolate chip cookies need a Nutrition Facts label for the bake sale packaging. Recipe is cookies.txt,"
            " ingredient data is ingredients.csv."),
}
inputs = {}
for case, (title, servings, lines, recipe, prompt) in CASES.items():
    (FILES / case).mkdir(parents=True, exist_ok=True)
    write_sheet(case, {identifier for _, _, identifier in lines})
    texts = [f"{a} {u} {name_of(i)}".replace("  ", " ") if u else f"{a} {(PLURALS.get(i) or name_of(i) + 's') if panel.amount(a) > 1 else name_of(i)}"
             for a, u, i in lines]
    files = {"ingredients.csv": f"use-cases/files/{case}/ingredients.csv"}
    if recipe:
        (FILES / case / recipe).write_text(f"{title}\nServes {servings}\n\n" + "".join(t + "\n" for t in texts))
        files[recipe] = f"use-cases/files/{case}/{recipe}"
        assert recipe_file(case, recipe) == (servings, [parse(t) for t in texts])
        given = f'*recipe_file("{case}", "{recipe}")'
        names = "answer, check_answer, recipe_file, sheet"
        head = ""
    else:
        head = ("# The servings and the recipe's lines, as the prompt gives them.\n"
                f"SERVINGS = {servings}\nLINES = [parse(line) for line in {texts!r}]\n")
        given = "SERVINGS, LINES"
        names = "answer, check_answer, parse, sheet"
    inputs[case] = (sheet(case), servings, [parse(t) for t in texts])
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of nutrition-facts-label: {title}, per serving."""\n\n'
        f"from panel import {names}\n\n{head}"
        f'EXPECTED = answer(sheet("{case}"), {given})\n\n\n'
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(*inputs[case]))

right = {case: answer(*args) for case, args in inputs.items()}


def changes(text, mistake):
    found = [case for case, args in inputs.items() if mistake(*args) != right[case]]
    assert found, text
    print(f"{text}: changes cases {found}")


def patched(**names):
    def run(*args):
        saved = {name: getattr(label, name) for name in names}
        rules = dict(label.RULES)
        for name, value in names.items():
            setattr(label, name, value)
            label.RULES.update({key: value for key, rule in rules.items() if rule is saved[name]})
        try:
            return answer(*args)
        finally:
            for name, value in saved.items():
                setattr(label, name, value)
            label.RULES.update(rules)
    return run


changes("whole recipe, not per serving", lambda table, servings, lines: answer(table, 1, lines))
changes("ties rounded to even", patched(nearest=lambda value, step: Fraction(round(value / step)) * Fraction(step)))


def unrounded_dv(table, servings, lines):
    exact = panel.per_serving(table, servings, lines)
    out = answer(table, servings, lines)
    for nutrient, daily in label.DAILY_VALUES.items():
        title = panel.LABELS[nutrient]
        dv = int(label.nearest(exact[nutrient.value] * 100 / daily, 1))
        out = [line.rsplit(", ", 1)[0] + f", {dv}%" if line.startswith(title + ":") else line for line in out]
    return out


changes("% DV from the unrounded amount", unrounded_dv)
changes("less than 1 g declared as 1 g", patched(grams=lambda value: label.Declared(Fraction(0)) if value < label.HALF
                                                 else label.Declared(label.nearest(value, 1))))
changes("calories above 50 to the nearest 5", patched(calories=lambda value: Fraction(0) if value < 5 else label.nearest(value, 5)))
changes("fat under 5 g to the nearest 1", patched(fat=lambda value: label.Declared(Fraction(0)) if value < label.HALF
                                                  else label.Declared(label.nearest(value, 1))))
changes("sodium above 140 to the nearest 5", patched(sodium=lambda value: label.Declared(Fraction(0)) if value < 5
                                                     else label.Declared(label.nearest(value, 5))))
changes("cholesterol 2 to 5 mg declared as 5 mg", patched(cholesterol=lambda value: label.Declared(Fraction(0)) if value < 2
                                                          else label.Declared(label.nearest(value, 5))))
