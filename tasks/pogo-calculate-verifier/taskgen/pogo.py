"""The five cases' shared solver and check (copied into tasks/pogo-calculate-verifier/verifiers/pogo.py): every IV spread
and level that fits a catch, by the student's iv.candidates over the saved Game Master facts, and the final reply's
answer."""

import json
import re
from pathlib import Path

from contract import Encounter, IVInput
from iv import candidates


def solve(pokemon, encounter, cp, trainer_level=None, hp=None, stars=None):
    """One line per spread and level, ``<attack>/<defense>/<hp> at level <n>``; ``none`` when nothing fits."""
    catch = IVInput(pokemon, Encounter(encounter), cp, trainer_level, hp, stars, None, None, None)
    lines = [f"{s.attack}/{s.defense}/{s.hp} at level {level}" for s in candidates(catch) for level in s.levels]
    return lines or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(lines) != sorted(expected):
        missing = [line for line in expected if line not in lines]
        wrong = [line for line in lines if line not in expected or lines.count(line) > 1]
        return {"correct": False, "reason": f"the spreads are {expected!r}, not {lines!r}: missing {missing!r}, "
                                            f"wrong {wrong!r}"}
    return {"correct": True, "reason": "exactly the spreads and levels that fit"}
