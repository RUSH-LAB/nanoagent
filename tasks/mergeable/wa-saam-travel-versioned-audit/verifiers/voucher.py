"""A case's answer lines, computed by the student's rules.oracle from the voucher facts the prompt states, and the
check of a run's answer."""

import json
import re
from pathlib import Path

from rules import oracle
from world import REGIMES

AIRPORTS = {"SEA": True, "ORD": True, "BOS": True, "NRT": False, "HNL": False}  # code: in the continental US


def answer(scenario, traveler_type):
    """`Cabin`, `Mileage`, `Lodging`, `Same-day meals` and `Total` lines. ``scenario`` holds the student's voucher
    fields; airports are codes."""
    world = {"regimes": REGIMES, "travelers": {"T": {"traveler_type": traveler_type}},
             "airports": {code: {"code": code, "continental_us": inside} for code, inside in AIRPORTS.items()}}
    found = oracle(world, {**scenario, "traveler_id": "T"})
    cabin = found["reimbursable_cabin"] or "no airfare"
    lodging = (f"{found['lodging_basis']}, {dollars(found['lodging_per_night_cents'])} a night"
               if found["lodging_basis"] else "none")
    meals = {True: "yes", False: "no", None: "not a same-day trip"}[found["meals_eligible_same_day"]]
    return [f"Cabin: {cabin}", f"Mileage: {dollars(found['mileage_cents'])}", f"Lodging: {lodging}",
            f"Same-day meals: {meals}", f"Total: {dollars(found['total_reimbursable_cents'])}"]


def dollars(cents):
    return f"${cents / 100:,.2f}"


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s+", " ", re.sub(r"\s*,\s+", ", ", re.sub(r"\s*:\s*", ": ", line, count=1))) for line in got]
    for line, want in zip(got, expected):
        if line.lower() != want.lower():
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "the cabin, mileage, lodging, meals and total are right"}
