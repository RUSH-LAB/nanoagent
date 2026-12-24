"""A case's config.json and the serving facts its prompt states, planned with the student's expected_plan, and the check."""

import json
import re
from pathlib import Path

from contract import CaseOutput
from plan import FIELDS, case_problem, expected_plan

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
LABELS = ("Parameters", "Weight bytes", "KV bytes per token", "KV bytes per sequence", "Usable bytes", "Max batch")


def lines(case: str, gpu: str, reserved: str, context: int, kv_dtype: str) -> list[str]:
    """kv_dtype is the KV cache's dtype the prompt asks for, or auto (the weights' own)."""
    planned = CaseOutput(int(case), (CASES / case / "config.json").read_text(encoding="utf-8"), gpu, reserved, context, kv_dtype)
    assert case_problem(planned) is None, case_problem(planned)
    plan = expected_plan(planned)
    return [f"{label}: {plan[field]}" for label, field in zip(LABELS, FIELDS, strict=True)]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_lines(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    for mine, want in zip(got, expected):
        if mine != want:
            return {"correct": False, "reason": f"the answer says {mine!r}, not {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}: {got}"}
    return {"correct": True, "reason": "all six sizes are right"}
