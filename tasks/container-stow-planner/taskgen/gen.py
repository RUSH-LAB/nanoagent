"""Writes container-stow-planner's cases from the student's seeds: a loading list and a draft deck plan as CSV, the
vessel facts in the prompt, and a verifier that recomputes the answer. Run from the repo root with .venv/bin/python."""

import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from search import build_case, profile  # noqa: E402
from contract import Kind  # noqa: E402

TASK = Path("tasks/container-stow-planner")
OWNERS = ["TGHU", "MSCU", "CAIU", "TRHU", "SEGU", "BMOU", "TCLU", "FCIU", "GESU", "CRSU"]


def check_digit(code):
    values = {}
    number = 10
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if number % 11 == 0:
            number += 1
        values[letter] = number
        number += 1
    total = sum((values[c] if c.isalpha() else int(c)) * 2 ** i for i, c in enumerate(code))
    return total % 11 % 10


def slots(plugs):
    words = [f"stack {stack} tier {tier}" for stack, tier in plugs]
    return ", ".join(words[:-1]) + f" and {words[-1]}" if len(words) > 1 else words[0]


# case: (seed, rotation of four ports, prompt with {plugs}, {limit}, {balance}, {r} the rotation in words)
CASES = {
    "001": (3, ["Kodiak", "Dutch Harbor", "Akutan", "Adak"],
            "Our planning tool flagged the draft deck plan for Thursday's sailing. The loading list and the draft are "
            "attached as loading_list.csv and draft_plan.csv. We call {r}. Reefer plugs are at {plugs}, each stack is "
            "rated for {limit} t, and the chief mate wants port and starboard within {balance} t of each other. Which "
            "single swap of two boxes would fix the plan?"),
    "002": (12, ["Nassau", "Freeport", "Marsh Harbour", "George Town"],
            "draft plan doesn't pass, see draft_plan.csv and loading_list.csv. rotation is {r}. plugs at {plugs}, "
            "stack limit {limit} t, max list difference {balance} t. what swaps fix it?"),
    "003": (16, ["Apra", "Saipan", "Tinian", "Rota"],
            "Hi, I'm covering for our planner this week and the deck plan she left (draft_plan.csv, with the loading "
            "list in loading_list.csv) is breaking the rules somewhere. The voyage goes {r}. The ship has reefer "
            "sockets at {plugs}, a stack weight limit of {limit} tonnes and a port/starboard limit of {balance} tonnes. "
            "Can it be fixed just by swapping two containers?"),
    "004": (53, ["Suva", "Lautoka", "Levuka", "Savusavu"],
            "Before I send this deck plan to the terminal, can you check whether one swap sorts it out? Files are "
            "draft_plan.csv and loading_list.csv. Port order {r}. Plugs at {plugs}, {limit} t per stack, and no more "
            "than {balance} t between the two sides."),
    "005": (248, ["Tromso", "Hammerfest", "Honningsvag", "Vardo"],
            "We're loading tonight and the draft plan in draft_plan.csv fails the check. Loading list is "
            "loading_list.csv. We discharge at {r}, in that order. Reefer plugs: {plugs}. Stack limit {limit} t, "
            "port/starboard difference at most {balance} t. Which two containers should trade places?"),
}
VERIFIER = '''"""Use case {case} of container-stow-planner: the single swaps that fix the draft deck plan."""

from stow import answer, check_answer

# What the prompt says about the voyage and the vessel.
ROTATION = {rotation}
PLUGS = {plugs}
STACK_LIMIT = {limit}
BALANCE_LIMIT = {balance}
EXPECTED = answer("{case}", ROTATION, PLUGS, STACK_LIMIT, BALANCE_LIMIT)


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (seed, rotation, prompt) in CASES.items():
    stow = build_case(seed)
    right, caught = profile(stow)
    rng = random.Random(case)
    owners = rng.sample(OWNERS, len(stow.containers))
    numbers = {}
    for box, owner in zip(stow.containers, owners):
        code = owner + f"{rng.randint(100000, 999999)}"
        numbers[box.id] = code + str(check_digit(code))
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    rows = list(stow.containers)
    rng.shuffle(rows)
    with (folder / "loading_list.csv").open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["Container No.", "ISO Type", "Gross Weight (t)", "POD", "IMDG Class"])
        for box in rows:
            iso = "22R1" if box.kind is Kind.REEFER else "22G1"
            imdg = rng.choice(["3", "8", "9", "2.1"]) if box.kind is Kind.HAZMAT else ""
            out.writerow([numbers[box.id], iso, box.weight, rotation[box.discharge_port - 1], imdg])
    with (folder / "draft_plan.csv").open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["Container No.", "Stack", "Tier"])
        for spot in stow.draft:
            out.writerow([numbers[spot.container], spot.stack, spot.tier])
    plugs = [(slot.stack, slot.tier) for slot in stow.plugs]
    words = ", ".join(rotation[:-1]) + f", then {rotation[-1]}"
    text = prompt.format(r=words, plugs=slots(plugs), limit=stow.stack_limit, balance=stow.balance_limit)
    body = {"prompt": text, "verifier": f"verifiers/verifier_{case}.py",
            "files": {name: f"use-cases/files/{case}/{name}" for name in ("loading_list.csv", "draft_plan.csv")}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(
        case=case, rotation=rotation, plugs=plugs, limit=stow.stack_limit, balance=stow.balance_limit),
        encoding="utf-8")
    print(case, seed, sorted(tuple(sorted(numbers[c] for c in pair)) for pair in right), caught)
