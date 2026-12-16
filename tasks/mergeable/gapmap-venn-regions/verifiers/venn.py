"""The five cases' shared solver (copied into tasks/gapmap-venn-regions/verifiers/venn.py): reads a case's tagged
reading list (papers.csv), places its papers with the student's rules.regions, and checks the final reply's answer."""

import csv
import json
import re
from pathlib import Path

from rules import regions

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def papers(case):
    with open(FILES / case / "papers.csv", encoding="utf-8-sig", newline="") as file:
        return [{"paper_id": row["Paper"], "concepts": [tag.strip() for tag in row["Tags"].split(";") if tag.strip()]}
                for row in csv.DictReader(file)]


def solve(case, a, b, c):
    """The answer's lines, the region labels naming the tags in the order asked."""
    found = regions(papers(case), a, b, c)
    labels = {"a_only": f"{a} only", "b_only": f"{b} only", "c_only": f"{c} only", "ab_only": f"{a} and {b} only",
              "ac_only": f"{a} and {c} only", "bc_only": f"{b} and {c} only", "abc": "all three"}
    return [f"{labels[name]}: {', '.join(ids) or 'none'}" for name, ids in found.items()]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        wrong = next((f"{got!r} should be {want!r}" for got, want in zip(lines, expected) if got != want),
                     f"{len(lines)} lines, not {len(expected)}")
        return {"correct": False, "reason": f"the answer is {lines!r}, not {expected!r}: {wrong}"}
    return {"correct": True, "reason": "every paper is in its region"}
