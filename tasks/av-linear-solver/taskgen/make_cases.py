"""Writes av-linear-solver's five use cases and verifiers, and checks that every plausible mistake changes some case's answer.

    python3 make_cases.py <the task's folder>
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

TASK = Path(sys.argv[1])
sys.path.insert(0, str(TASK / "verifiers"))
from linear import answer, status  # noqa: E402

# (what, the unknowns in the order the prompt first mentions them, A, b, prompt); b's money in dollars, as the prompt says it.
CASES = [
    ("the coffee run receipts", ["latte", "croissant", "orange juice"],
     [[2, 1, 1], [1, 2, 2], [3, 0, 1]], ["15.75", "18", "17"],
     "Our office does a coffee run every morning and the café's receipts only show the total, which is a pain for expenses. Monday we got two lattes, a croissant and an orange juice for $15.75. Tuesday was one latte, two croissants and two juices for $18. Wednesday three lattes and a juice, $17. How much is each thing?"),
    ("the snack hut", ["hot dog", "drink"],
     [[2, 3], [4, 6]], ["12", "25"],
     "Quick one. At my kid's football the snack hut charged me $12 for 2 hot dogs and 3 drinks, and my partner paid $25 for 4 hot dogs and 6 drinks. What's a hot dog and what's a drink?"),
    ("the bakery", ["loaf", "bagel", "coffee"],
     [[1, 2, 1], [2, 1, 3], [3, 3, 4]], ["9", "15", "24"],
     "I'm trying to work out the prices at the bakery near work since they don't put them up. A loaf, two bagels and a coffee came to $9. Another day two loaves, a bagel and three coffees was $15, and when I got stuff for the team, three loaves, three bagels and four coffees, it was $24. What does each thing cost?"),
    ("the school play tickets", ["adults", "students", "children", "seniors"],
     [[1, 1, 1, 1], [10, 6, 4, 7], [0, 1, 0, -2], [-1, 0, 1, 0]], ["412", "2676", "0", "40"],
     "Forwarding this from our PTA treasurer: \"We sold 412 tickets for the school play and took $2,676. Adults were $10, students $6, children $4 and seniors $7. I didn't keep the breakdown, but I remember there were twice as many students as seniors, and 40 more children than adults. Can someone work out how many of each we sold for the report?\""),
    ("the algebra homework", ["x", "y", "z"],
     [[2, 1, -1], [1, -1, 1], [1, 2, 3]], ["1", "3", "3"],
     "My son is stuck on his algebra homework and honestly so am I. It's 2x plus y minus z equals 1, x minus y plus z equals 3, and x plus 2y plus 3z equals 3. He says the answers come out as horrible numbers. What are x, y and z?"),
]

for number, (what, names, matrix, rhs, prompt) in enumerate(CASES, 1):
    case = f"{number:03d}"
    (TASK / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of av-linear-solver: {what}, the facts its prompt states as A x = b."""

from fractions import Fraction

from linear import answer, check_answer

NAMES = {names}
A = {matrix}
B = [{", ".join(f'Fraction("{value}")' for value in rhs)}]
EXPECTED = answer(NAMES, A, B)


def check(run):
    return check_answer(run, NAMES, A, B)
''', encoding="utf-8")

# Each plausible mistake must change some case's answer.
solved = [(status(matrix, [Fraction(value) for value in rhs]), names, matrix, rhs) for _, names, matrix, rhs, _ in CASES]
kinds = [kind for (kind, _), *_ in solved]
print("statuses:", kinds)
assert {"one", "none", "many"} <= set(kinds)
rounded = [f"{number:03d}" for number, ((kind, solution), *_) in enumerate(solved, 1) if kind == "one" and any(round(value, 2) != value for value in solution)]
print("rounding to cents changes cases", rounded)
assert rounded
# Solving only the first n-1 facts (dropping one) and calling it done: a system that is not "one" then looks solved.
dropping = [f"{number:03d}" for number, ((kind, _), *_) in enumerate(solved, 1) if kind != "one"]
print("treating a system as solvable changes cases", dropping)
# Values in a different order: every case with one solution has distinct values.
assert all(len(set(solution)) == len(solution) for (kind, solution), *_ in solved if kind == "one")
for _, names, matrix, rhs, _ in CASES:
    print(answer(names, matrix, [Fraction(value) for value in rhs]))
