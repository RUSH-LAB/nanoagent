"""The five cases' shared solver (copied into tasks/navigation-trap-mapper/verifiers/navmap.py): reads the crawler's
outlinks export (all_outlinks.csv), finds the trap pages with the student's checks.traps, and checks the final reply's
answer."""

import csv
import json
import re
from pathlib import Path
from types import SimpleNamespace

from checks import traps

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def solve(case, start, target):
    """The pages reachable from ``start`` that cannot reach ``target``, as the export's URLs, sorted, or ``["none"]``."""
    links = {}
    with open(FILES / case / "all_outlinks.csv", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            links.setdefault(row["Source"], [])
            links.setdefault(row["Destination"], [])
            if row["Destination"] not in links[row["Source"]]:
                links[row["Source"]].append(row["Destination"])
    graph = SimpleNamespace(start_page_id=start, target_page_id=target,
                            pages=[SimpleNamespace(page_id=page, links=found) for page, found in links.items()])
    return sorted(traps(graph)) or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines == ["none"]:
        lines = []
    if expected == ["none"]:
        expected = []
    if sorted(lines) != sorted(expected) or len(set(lines)) != len(lines):
        missing = sorted(set(expected) - set(lines))
        extra = sorted(set(lines) - set(expected))
        return {"correct": False, "reason": f"the trap pages are {sorted(expected)!r}, not {lines!r}: missing "
                                            f"{missing!r}, not traps {extra!r}"}
    return {"correct": True, "reason": "exactly the trap pages"}
