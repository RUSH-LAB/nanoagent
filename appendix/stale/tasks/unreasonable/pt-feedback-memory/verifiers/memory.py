"""The student's memory retrieval (src/plugin/logic.py: solve), a case's memory store read from its memories.csv, and
the check of the final reply's <answer> block."""

import csv
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def solve(x):
    cutoff = datetime.strptime(x["cutoff"], "%Y-%m-%dT%H:%M:%S%z")
    rows = []
    for r in x["memories"]:
        if not r["resolved_at"]:
            continue
        age = cutoff - datetime.strptime(r["resolved_at"], "%Y-%m-%dT%H:%M:%S%z")
        if age < timedelta(0) or age > timedelta(days=x["ttl_days"]):
            continue
        score = (
            4 * int(r["profile"] == x["profile"])
            + 2 * int(r["symbol"] == x["symbol"])
            + int(r["regime"] == x["regime"])
        )
        if score:
            rows.append((r, score))
    rows.sort(key=lambda p: p[0]["id"])
    rows.sort(key=lambda p: p[0]["resolved_at"], reverse=True)
    rows.sort(key=lambda p: p[0]["utility"], reverse=True)
    rows.sort(key=lambda p: p[1], reverse=True)
    return {"hits": [{"id": r["id"], "score": s} for r, s in rows[: x["top_k"]]]}


def read_memories(case):
    with open(CASES / case / "memories.csv", newline="", encoding="utf-8") as handle:
        return [{**row, "utility": int(row["utility"])} for row in csv.DictReader(handle)]


def expected(case, profile, symbol, regime, cutoff, ttl_days, top_k):
    """The answer lines: one Hit line per returned memory, in rank order, then the count."""
    found = solve({"memories": read_memories(case), "profile": profile, "symbol": symbol, "regime": regime,
                   "cutoff": cutoff, "ttl_days": ttl_days, "top_k": top_k})["hits"]
    return [*(f"Hit: {hit['id']} (score {hit['score']})" for hit in found), f"Hits: {len(found)}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [re.sub(r"\s+", " ", line.strip()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if got != want:
            return {"correct": False, "reason": f"line {index + 1} is {got!r}, expected {want!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "the memories, their scores and their order are right"}
