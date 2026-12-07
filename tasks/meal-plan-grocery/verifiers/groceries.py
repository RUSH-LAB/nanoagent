"""The shared solver and check of meal-plan-grocery: the household's recipe and pantry sheets and the week's plan
(from the message) turned into the submission's types, the shopping list and flags computed by its rules.shopping."""

import csv
import json
import re
from pathlib import Path

from contract import Family, Line, Meal, Recipe, Stock, UnitRow
from rules import shopping

TASK = Path(__file__).resolve().parent.parent
FILES = TASK / "use-cases/files"


def rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def units() -> dict[str, UnitRow]:
    return {row["unit"]: UnitRow(row["unit"], Family(row["family"]), row["factor"])
            for row in rows(TASK / "skill/plan-groceries/units.csv")}


def recipes(case: str) -> dict[str, Recipe]:
    found: dict[str, Recipe] = {}
    for row in rows(FILES / case / "recipes.csv"):
        recipe = found.setdefault(row["Recipe"], Recipe(row["Recipe"], row["Serves"], []))
        recipe.lines.append(Line(row["Ingredient"], row["Amount"], row["Unit"]))
    return found


def expected(case: str, plan: list[tuple[str, int]]) -> list[str]:
    pantry = [Stock(row["Ingredient"], row["Amount"], row["Unit"]) for row in rows(FILES / case / "pantry.csv")]
    items, flags = shopping([Meal(name, str(servings)) for name, servings in plan], pantry, recipes(case), units())
    return ([f"Buy: {item.ingredient} {item.amount} {item.unit.value}" for item in items] or ["Buy: nothing"]) + [
        f"Flag: {flag.ingredient}" for flag in flags]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_list(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line in got:
        if line not in expected:
            return {"correct": False, "reason": f"{line!r} is not one of {expected}"}
    missing = [line for line in expected if line not in got]
    if missing or len(got) != len(expected):
        return {"correct": False, "reason": f"the answer lacks {missing} or repeats a line"}
    return {"correct": True, "reason": "every item to buy and every flag"}
