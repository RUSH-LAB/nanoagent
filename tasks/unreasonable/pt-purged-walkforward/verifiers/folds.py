"""The shared solver and check of pt-purged-walkforward: the daily bars' dates as the sessions, the folds from the
submission's logic.solve, written as the skill's date ranges."""

import csv
import json
import re
from pathlib import Path

from logic import solve

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def expected(case: str, name: str, train: int, validation: int, test: int, horizon: int, embargo: int) -> list[str]:
    with (FILES / case / name).open(encoding="utf-8", newline="") as handle:
        sessions = [row["date"] for row in csv.DictReader(handle)]
    folds = solve({"sessions": sessions, "train_size": train, "validation_size": validation, "test_size": test,
                   "label_horizon": horizon, "embargo": embargo})["folds"]
    return [f"Fold {n}: train {f['train'][0]} to {f['train'][-1]}; validation {f['validation'][0]} to "
            f"{f['validation'][-1]}; test {f['test'][0]} to {f['test'][-1]}" for n, f in enumerate(folds, 1)] or [
        "Folds: none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_folds(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every complete fold and its date ranges"}
