"""The five cases' shared solver and check (copied into tasks/vc-yc-extractor/verifiers/extract.py): reads the saved YC
Startup Directory page with the student's src/plugin/directory.py (copied as directory.py, its snapshot path pointed at
the case's attachment), keeps the companies the student's keeps() accepts for the case's filter, and checks the final
reply's answer."""

import json
import re
from pathlib import Path
from types import SimpleNamespace

import directory
from contract import SeasonFilter

PAGE = Path(__file__).resolve().parent.parent / "use-cases" / "files" / "001" / "yc_directory.html"
directory.SNAPSHOT = PAGE


def solve(industry, season, year_from, year_to):
    """The names of the companies the filter keeps, in page order; ["none"] when it keeps none."""
    task = SimpleNamespace(industry=industry, season=SeasonFilter(season), year_from=year_from, year_to=year_to)
    return [record.name for record in directory.pin_matches(task, None).companies] or ["none"]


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
        return {"correct": False, "reason": f"the matching companies are {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "exactly the matching companies"}
