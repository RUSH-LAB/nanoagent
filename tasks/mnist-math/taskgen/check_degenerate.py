"""For mnist-math: (1) each sheet, read by SKILL.md's layout rules, has exactly the rows and digit counts its verifier's
SHEETS gives; (2) every plausible mistake changes at least one case's answer.

usage: python check_degenerate.py <repo tasks/mnist-math>"""

import math
import sys
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, Decimal
from importlib import import_module
from pathlib import Path

from PIL import Image

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from answer import solve  # noqa: E402

OPERATIONS = {"001": "add", "002": "subtract", "003": "average", "004": "divide", "005": "add"}
CASES = {case: import_module(f"verifier_{case}") for case in OPERATIONS}

# (1) layout
for case, module in CASES.items():
    for name, numbers in module.SHEETS.items():
        sheet = Image.open(task / "use-cases/files" / case / name)
        width, height = sheet.size
        assert sheet.mode == "L" and width % 28 == 0 and height % 28 == 0, name
        found = []
        for row in range(height // 28):
            inked = [sheet.crop((c * 28, row * 28, c * 28 + 28, row * 28 + 28)).getextrema()[0] < 255 for c in range(width // 28)]
            if any(inked):
                count = inked.index(False) if False in inked else len(inked)
                assert not any(inked[count:]), f"{case} {name} row {row}: a blank box inside the number"
                found.append(count)
        assert found == [len(n) for n in numbers], f"{case} {name}: rows {found}"
print("every sheet holds exactly its SHEETS rows, laid out as SKILL.md says")


# (2) mistakes: each maps (operation, sheets) to the answer lines a wrong reading gives
def numbers_of(sheets):
    return [int(d) for written in sheets.values() for d in written]


def lines(numbers, result, written=None):
    shown = written or [str(n) for n in numbers]
    return [f"Number {i}: {n}" for i, n in enumerate(shown, 1)] + [f"Result: {result}"]


def with_numbers(operation, numbers):
    return solve(operation, {"all": [str(n) for n in numbers]})


def average_rounded(numbers, rounding):
    return str((Decimal(sum(numbers)) / len(numbers)).quantize(Decimal("0.01"), rounding))


MISTAKES = {
    "subtract reordered to stay positive": lambda op, s: lines(numbers_of(s), abs(numbers_of(s)[0] - sum(numbers_of(s)[1:])))
    if op == "subtract" else None,
    "average rounded half to even": lambda op, s: lines(numbers_of(s), average_rounded(numbers_of(s), ROUND_HALF_EVEN))
    if op == "average" else None,
    "average truncated": lambda op, s: lines(numbers_of(s), average_rounded(numbers_of(s), ROUND_DOWN))
    if op == "average" else None,
    "divide quotient rounded to nearest": lambda op, s: lines(
        numbers_of(s), f"{round(numbers_of(s)[0] / numbers_of(s)[1])} remainder "
        f"{numbers_of(s)[0] - round(numbers_of(s)[0] / numbers_of(s)[1]) * numbers_of(s)[1]}") if op == "divide" else None,
    "divide as a decimal": lambda op, s: lines(numbers_of(s), f"{numbers_of(s)[0] / numbers_of(s)[1]:.2f}")
    if op == "divide" else None,
    "leading zeros kept": lambda op, s: lines(numbers_of(s), solve(op, s)[-1][8:],
                                              [d for w in s.values() for d in w]),
    "sheets in file-name order, not the order named": lambda op, s: solve(op, dict(reversed(list(s.items())))),
    "rows read bottom up": lambda op, s: with_numbers(op, numbers_of(s)[::-1]),
    "a blank line read as a 0": lambda op, s: with_numbers(op, numbers_of(s)[:1] + [0] + numbers_of(s)[1:]),
    "the last row missed": lambda op, s: with_numbers(op, numbers_of(s)[:-1]) if op != "divide" else None,
    "only the first sheet read": lambda op, s: solve(op, dict(list(s.items())[:1])),
    "subtract as first minus the rest's product": lambda op, s: lines(
        numbers_of(s), numbers_of(s)[0] - math.prod(numbers_of(s)[1:])) if op == "subtract" else None,
}

failed = False
for mistake, wrong in MISTAKES.items():
    changed = [case for case, module in CASES.items()
               if (got := wrong(OPERATIONS[case], module.SHEETS)) is not None and got != module.EXPECTED]
    print(f"{mistake}: changes {changed or 'NO CASE'}")
    failed |= not changed
sys.exit(1 if failed else 0)
