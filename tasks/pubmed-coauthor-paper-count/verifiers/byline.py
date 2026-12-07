"""What every pubmed-coauthor-paper-count verifier shares: the paper's byline as PubMed's ESummary gave it (saved
once by the taskgen script through the student's own loader), the student's count (src/plugin/authors.py:
personal_names), and the reply's one line checked."""

import json
import re
from pathlib import Path

AUTHOR = "Author"


def personal_names(byline):
    return [row["name"] for row in byline if row["authtype"] == AUTHOR]


def answer(byline):
    return [f"Authors: {len(personal_names(byline))}"]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got == expected:
        return {"correct": True, "reason": f"the answer is {got[0]}"}
    return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
