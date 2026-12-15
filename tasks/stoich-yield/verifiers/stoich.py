"""A case's answer lines, computed by the student's parser and balancing (formula.py, solver.py) and pin_yield's
limiting reagent and yield rules, and the check of a run's answer."""

import json
import re
from fractions import Fraction
from pathlib import Path

from formula import molar_mass, parse
from solver import balance

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def answer(reactants, products, given, target):
    """`Coefficients: ...` in the equation's order, `Limiting: ...` (every tied reactant, in the equation's order) and
    `Yield: x.xx g` of the target. ``given``: reactant formula -> grams as the person wrote them."""
    left, right = [parse(text) for text in reactants], [parse(text) for text in products]
    coefficients = balance(left, right)
    coefficient = dict(zip(reactants, coefficients))
    extents = {name: Fraction(grams) / molar_mass(parse(name)) / coefficient[name] for name, grams in given.items()}
    smallest = min(extents.values())
    target_at = products.index(target)
    grams = smallest * coefficients[len(reactants) + target_at] * molar_mass(right[target_at])
    return [f"Coefficients: {', '.join(map(str, coefficients))}",
            f"Limiting: {', '.join(name for name in reactants if extents.get(name) == smallest)}",
            f"Yield: {float(grams):.2f} g"]


def from_page(case, name, target):
    """A case's answer from the page the person attached: the reaction is its line holding `->`, the formulas on each
    side joined by ` + `, and a reactant's grams are on the line that starts with its formula, then a number and `g`."""
    text = (FILES / case / name).read_text(encoding="utf-8").splitlines()
    left, right = next(line for line in text if "->" in line).split("->")
    reactants, products = ([formula.strip() for formula in side.split(" + ")] for side in (left, right))
    given = {}
    for line in text:
        found = re.match(r"\s*(\S+)\s+(\d+(?:\.\d+)?)\s*g\b", line)
        if found and found[1] in reactants:
            given[found[1]] = found[2]
    return answer(reactants, products, given, target)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s+", " ", re.sub(r"\s*,\s*", ", ", re.sub(r"\s*:\s*", ": ", line, count=1))) for line in got]
    for line, want in zip(got, expected):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "the coefficients, limiting reagent and yield are right"}
