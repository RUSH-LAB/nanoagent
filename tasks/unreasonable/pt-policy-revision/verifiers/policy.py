"""What every pt-policy-revision verifier shares: the feedback rows (the case's feedback.csv, or the rows its prompt
lists), the student's solve (src/plugin/logic.py, copied below), and the reply's answer lines checked."""

import csv
import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def solve(x):
    eligible = sorted(
        [r for r in x["feedback"] if r["resolved_at"] <= x["cutoff"] and r["split"] == "calibration"],
        key=lambda r: r["id"],
    )
    losses = []
    for threshold in sorted(x["candidates"]):
        loss = 0
        for r in eligible:
            if r["strength"] < threshold:
                loss += 1
            elif not r["correct"]:
                loss += 3
        losses.append({"threshold": threshold, "cost": loss})
    best = min(losses, key=lambda r: (r["cost"], abs(r["threshold"] - x["current_threshold"]), r["threshold"]))
    return {"chosen_threshold": best["threshold"], "losses": losses, "evidence_ids": [r["id"] for r in eligible]}


def row(identifier, strength, correct, resolved_at, split):
    return {"id": identifier, "strength": strength, "correct": correct, "resolved_at": resolved_at, "split": split}


def feedback_csv(case):
    with (FILES / case / "feedback.csv").open(encoding="utf-8", newline="") as handle:
        return [row(r["id"], int(r["strength"]), r["correct"] == "true", r["resolved_at"], r["split"])
                for r in csv.DictReader(handle)]


def answer(feedback, cutoff, candidates, current):
    """The answer lines; times are all YYYY-MM-DDTHH:MM:SSZ, so text order is time order."""
    result = solve({"feedback": feedback, "cutoff": cutoff, "candidates": candidates, "current_threshold": current})
    return ([f"Chosen threshold: {result['chosen_threshold']}"]
            + [f"Cost at {loss['threshold']}: {loss['cost']}" for loss in result["losses"]]
            + [f"Rows used: {', '.join(result['evidence_ids']) or 'none'}"])


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": "every line is right"}
