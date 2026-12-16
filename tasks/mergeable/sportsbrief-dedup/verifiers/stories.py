"""The shared solver and check of sportsbrief-dedup: the CMS export read into the submission's reports, its pairs
and duplicates at the shingle size and threshold the message gives."""

import csv
import json
import re
from pathlib import Path

from rules import duplicates, pairs

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def expected(case: str, size: int, threshold: int) -> list[str]:
    with (FILES / case / "stories.csv").open(encoding="utf-8", newline="") as handle:
        reports = [{"id": row["Story ID"], "published": row["Published (UTC)"], "text": row["Text"]}
                   for row in csv.DictReader(handle)]
    redundant, _ = duplicates(reports, pairs(reports, size), threshold)
    return [f"{entry['report']}: duplicate of {entry['duplicate_of']}" for entry in redundant] or ["Duplicates: none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_duplicates(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every redundant story and the story it copies, in publication order"}
