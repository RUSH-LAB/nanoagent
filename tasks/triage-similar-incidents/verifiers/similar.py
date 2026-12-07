"""The five cases' shared solver and check (copied into tasks/triage-similar-incidents/verifiers/similar.py): runs the
student's link.verify_task, unchanged, on the case's incident history and the new incident, and reads from its details
the past incident(s) whose summary has the highest Jaccard similarity over word 3-grams with the new one. The files sit
where the student's verify_task expects them (incidents/incidents-<seed>-<count>.jsonl and new-<seed>-<count>.jsonl
under the case's folder); the person attaches the history under another name and pastes the new incident's notes."""

import json
import re
from pathlib import Path
from types import SimpleNamespace

from link import verify_task

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def solve(case, seed, count, new_id):
    arguments = SimpleNamespace(seed=seed, count=count, new_id=SimpleNamespace(value=new_id))
    output = SimpleNamespace(incidents_file=f"incidents/incidents-{seed}-{count}.jsonl",
                             new_id=SimpleNamespace(value=new_id), match_id="", jaccard=-1.0, resolution="")
    details = verify_task(arguments, output, None, FILES / case)["details"]
    return [f"Match: {incident}" for incident in details["best_matches"]]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(line.casefold() for line in lines) != sorted(line.casefold() for line in expected):
        return {"correct": False, "reason": f"the closest past incidents are {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "exactly the closest past incidents"}
