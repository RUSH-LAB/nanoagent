"""Writes av-coin-change's five use cases and verifiers, and checks that every plausible mistake changes some case's answer.

    python3 make_cases.py <the task's folder>
"""
import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1])
sys.path.insert(0, str(TASK / "verifiers"))
from coins import answer, fewest, greedy  # noqa: E402

CASES = [
    ([9, 14, 20], 101, "the cupcake boxes",
     "I'm doing cupcakes for the year 3 bake sale, one for every kid, so 101 of them. The bakery only sells boxes of 9, 14 and 20. What's the fewest boxes I can buy?"),
    ([4, 6], 23, "the scout tents",
     "Taking 23 scouts camping next month. The hire place has 4 person and 6 person tents, and I want every tent full so nobody ends up rattling around on their own. How few tents can I get away with?"),
    ([30, 40, 60, 80], 210, "the kitchen base units",
     "My partner just sent me this: \"The wall for the base units is 210 cm and the kitchen place only does base cabinets 30, 40, 60 or 80 cm wide. Can we fill it with as few cabinets as possible? Fewer cabinets means fewer doors and handles to buy.\" Can you work it out for us?"),
    ([3, 5, 7], 41, "the rugby score",
     "Settle a pub argument. In rugby union a penalty is 3 points, an unconverted try 5 and a converted try 7. What's the smallest number of scores a team needs to finish on exactly 41?"),
    ([1, 15, 25], 330, "the old stamps",
     "Clearing out my dad's desk I found loads of old 1 cent, 15 cent and 25 cent stamps. I'd like to use them on a parcel that needs $3.30 postage, but the box is small, so as few stamps as possible please. Which ones should I stick on?"),
]

for number, (sizes, amount, what, prompt) in enumerate(CASES, 1):
    case = f"{number:03d}"
    (TASK / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}, indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of av-coin-change: {what}, sizes {sizes} and a total of {amount}."""

from coins import answer, check_answer

SIZES = {sizes}
AMOUNT = {amount}
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
''', encoding="utf-8")


# Each plausible mistake, as the first two lines it gives, must differ from EXPECTED's in some case.
def taking_largest(sizes, amount):
    taken, left = greedy(sizes, amount)
    return ["Possible: no"] if left else ["Possible: yes", f"Pieces: {len(taken)}"]


def going_over(sizes, amount):
    best = min(fewest(sizes, total) for total in range(amount, amount + max(sizes)) if fewest(sizes, total) is not None)
    return ["Possible: yes", f"Pieces: {best}"]


def stopping_short(sizes, amount):
    best = min(fewest(sizes, total) for total in range(max(0, amount - min(sizes) + 1), amount + 1) if fewest(sizes, total) is not None)
    return ["Possible: yes", f"Pieces: {best}"]


for mistake in (taking_largest, going_over, stopping_short):
    differs = [f"{number:03d}" for number, (sizes, amount, _, _) in enumerate(CASES, 1) if mistake(sizes, amount) != answer(sizes, amount)[:2]]
    print(f"{mistake.__name__}: changes cases {differs}")
    assert differs, mistake.__name__
