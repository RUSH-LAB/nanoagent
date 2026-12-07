"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/shape-scene-qa/verifiers && uv run --project ../env python ../taskgen/mutants.py
"""

import importlib
import json
import sys
from unittest import mock

sys.path.insert(0, ".")
import questions  # noqa: E402
import scene  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def run(n):
    name = next(iter(json.load(open(f"../use-cases/{n}.json"))["files"]))
    try:
        return scene.expected(n, name, V[n].QUESTION)
    except questions.IllPosed:
        return ["ill posed"]


FLIPPED = {"left_of": questions.PLACED["right_of"], "right_of": questions.PLACED["left_of"],
           "above": questions.PLACED["below"], "below": questions.PLACED["above"]}
UPWARD = {**questions.PLACED, "above": questions.PLACED["below"], "below": questions.PLACED["above"]}


def nearest_any(objects, question):
    """The nearest object of any kind, the target's filter ignored."""
    return ORIGINAL_ANSWER(objects, {**question, "target": {"size": "any", "color": "any", "shape": "any"}})


ORIGINAL_ANSWER = questions.answer
failed = False
for name, target, new in (("left/right and above/below swapped", "PLACED", FLIPPED),
                          ("y taken as growing upward", "PLACED", UPWARD)):
    with mock.patch.object(questions, target, new):
        wrong = [n for n in CASES if run(n) != V[n].EXPECTED]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
with mock.patch.object(scene, "answer", nearest_any):
    wrong = [n for n in CASES if run(n) != V[n].EXPECTED]
print(f"the target's filter ignored: changes {wrong or 'NOTHING'}")
failed |= not wrong


def picked_with_anchor(objects, question):
    anchor = questions.anchor_of(objects, question)
    if question["relation"] != "nearest_to":
        return ORIGINAL_PICKED(objects, question)
    targets = [item for item in objects if questions.matches(item, question["target"])]
    return anchor, [min(targets, key=lambda i: (i["x"] - anchor["x"]) ** 2 + (i["y"] - anchor["y"]) ** 2)]


ORIGINAL_PICKED = questions.picked
with mock.patch.object(questions, "picked", picked_with_anchor):
    wrong = [n for n in CASES if run(n) != V[n].EXPECTED]
print(f"the anchor counted as its own nearest: changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
