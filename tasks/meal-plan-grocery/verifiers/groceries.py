"""The shared solver and check of meal-plan-grocery: the household's recipe book (the case's recipes.txt), the week's
plan and the pantry (from the message) turned into the submission's types, the shopping list and flags computed by its
rules.shopping."""

import csv
import json
import re
from fractions import Fraction
from pathlib import Path

from contract import Family, Line, Meal, Recipe, Stock, UnitRow
from rules import shopping

TASK = Path(__file__).resolve().parent.parent


def rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def units() -> dict[str, UnitRow]:
    return {row["unit"]: UnitRow(row["unit"], Family(row["family"]), row["factor"])
            for row in rows(TASK / "skill/plan-groceries/units.csv")}


# How the recipe book writes a unit, and the unit in units.csv it is.
UNIT_WORDS = {"cup": "cup", "cups": "cup", "tbsp": "tbsp", "tsp": "tsp", "g": "g", "kg": "kg", "oz": "oz", "lb": "lb",
              "ml": "ml", "l": "l", "litre": "l", "litres": "l"}
TITLE = re.compile(r"(.+?) \(serves (\d+)\)")
LINE = re.compile(r"- (.+?), (\d+(?: \d+/\d+|/\d+)?)(?: (\S+))?")


def recipes(case: str, books: tuple[str, ...] = ("recipes.txt",)) -> dict[str, Recipe]:
    """The case's recipe books, the starting files ``books``: each "Name (serves N)" heading and its
    "- ingredient, amount [unit]" lines (a bare number is a count; "1 1/2" is one and a half), keyed by the recipe's
    name in lower case."""
    book, current = {}, None
    texts = [(TASK / f"use-cases/files/{case}/{name}").read_text(encoding="utf-8") for name in books]
    for text in "\n".join(texts).splitlines():
        if title := TITLE.fullmatch(text.strip()):
            current = Recipe(title[1].lower(), title[2], [])
            book[current.name] = current
        elif line := LINE.fullmatch(text.strip()):
            amount = sum(Fraction(part) for part in line[2].split())
            current.lines.append(Line(line[1], str(amount), UNIT_WORDS[line[3]] if line[3] else "count"))
    return book


def expected(case: str, plan: list[tuple[str, int]], pantry: list[tuple[str, str, str]],
             books: tuple[str, ...] = ("recipes.txt",)) -> list[str]:
    stock = [Stock(*item) for item in pantry]
    items, flags = shopping([Meal(name, str(servings)) for name, servings in plan], stock, recipes(case, books), units())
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
