"""A case's Nutrition Facts lines: the recipe's exact per-serving amounts (the student's table.py arithmetic, from
the case's ingredient sheet) declared by the student's label.declare, and the check of a run's answer.

The ingredient sheet is a CSV: ingredient, then the nutrients per 100 g (calories, total_fat_g, saturated_fat_g,
trans_fat_g, cholesterol_mg, sodium_mg, total_carbohydrate_g, dietary_fiber_g, total_sugars_g, added_sugars_g,
protein_g), then grams in one cup, tbsp, tsp and piece (empty when it has none). A recipe line is
`<amount> <unit> <ingredient>` or, for pieces, `<amount> <ingredient>`; the amount is a whole number, a decimal, a
fraction or a mixed number (1 1/2).
"""

import csv
import json
import re
from fractions import Fraction
from pathlib import Path

from contract import Nutrient
from label import declare

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
NUTRIENTS = ("calories", "total_fat_g", "saturated_fat_g", "trans_fat_g", "cholesterol_mg", "sodium_mg",
             "total_carbohydrate_g", "dietary_fiber_g", "total_sugars_g", "added_sugars_g", "protein_g")
MASS = {"g": Fraction(1), "kg": Fraction(1000), "oz": Fraction("28.349523125"), "lb": Fraction("453.59237")}
UNITS = {"cup": "cup", "cups": "cup", "tbsp": "tbsp", "tsp": "tsp", **{unit: unit for unit in MASS}}
LABELS = {
    Nutrient.TOTAL_FAT_G: "Total Fat", Nutrient.SATURATED_FAT_G: "Saturated Fat", Nutrient.TRANS_FAT_G: "Trans Fat",
    Nutrient.CHOLESTEROL_MG: "Cholesterol", Nutrient.SODIUM_MG: "Sodium",
    Nutrient.TOTAL_CARBOHYDRATE_G: "Total Carbohydrate", Nutrient.DIETARY_FIBER_G: "Dietary Fiber",
    Nutrient.TOTAL_SUGARS_G: "Total Sugars", Nutrient.ADDED_SUGARS_G: "Added Sugars", Nutrient.PROTEIN_G: "Protein",
}


def sheet(case, name="ingredients.csv"):
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return {row["ingredient"]: row for row in csv.DictReader(file)}


def amount(text):
    whole, _, part = text.partition(" ")
    return Fraction(whole) + (Fraction(part) if part else 0)


def parse(line):
    """(amount, unit or "piece", ingredient) of a recipe line."""
    found = re.fullmatch(r"(\d+(?: \d+/\d+)?|\d+/\d+|\d*\.\d+)\s+(.+)", line.strip())
    value, rest = amount(found[1]), found[2]
    word, _, name = rest.partition(" ")
    if word.lower() in UNITS and name:
        return value, UNITS[word.lower()], name.strip()
    return value, "piece", rest.strip()


def recipe_file(case, name):
    """(servings, lines) of a recipe file: a `Serves N` line and the ingredient lines, each starting with a number."""
    text = (FILES / case / name).read_text(encoding="utf-8").splitlines()
    servings = int(re.search(r"serves (\d+)", "\n".join(text), re.I)[1])
    return servings, [parse(line) for line in text if re.match(r"\s*[\d.]", line)]


def row_of(table, name):
    if name in table:
        return table[name]
    for plural in ("es", "s"):  # 2 tomatoes, 2 eggs
        if name.endswith(plural) and name[:-len(plural)] in table:
            return table[name[:-len(plural)]]
    raise KeyError(name)


def per_serving(table, servings, lines):
    """The exact grams and nutrients per serving (the student's line_grams and nutrient_totals)."""
    totals = dict.fromkeys(("grams", *NUTRIENTS), Fraction(0))
    for value, unit, name in lines:
        row = row_of(table, name)
        grams = value * (MASS[unit] if unit in MASS else Fraction(row[f"{unit}_g"]))
        totals["grams"] += grams
        for key in NUTRIENTS:
            totals[key] += grams * Fraction(row[key]) / 100
    found = {key: total / servings for key, total in totals.items()}
    found["calories_kcal"] = found.pop("calories")
    return found


def number(value):
    return f"{float(value):g}"


def answer(table, servings, lines):
    """The panel's lines, as the skill writes them."""
    panel = declare(per_serving(table, servings, lines))
    out = [f"Serving size: {panel.serving_size_g} g", f"Calories: {panel.calories}"]
    for row in panel.rows:
        unit = row.nutrient.value.rsplit("_", 1)[1]
        amount_text = f"less than {number(row.amount)} {unit}" if row.less_than else f"{number(row.amount)} {unit}"
        out.append(f"{LABELS[row.nutrient]}: {amount_text}" + ("" if row.dv is None else f", {row.dv}%"))
    return out


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s+", " ", re.sub(r"\s*([:,%])", r"\1", line)).lower() for line in got]
    for line, want in zip(got, expected):
        if line != want.lower():
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every line of the panel is right"}
