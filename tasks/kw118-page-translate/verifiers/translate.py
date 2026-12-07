"""A case's answer lines, computed by the student's logic.compute, the readers of a case's page table and trace
files, and the check of a run's answer.

page_table.csv has columns page, valid (1 or 0), frame and writable (1 or 0); a trace has one request per line,
`R` or `W` then the address in hex (0x...) or decimal.
"""

import csv
import json
import re
from pathlib import Path

from contract import Access, ComputeInput, Entry, Request, Status
from logic import compute

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
WORDS = {Status.OK: "ok", Status.ADDRESS: "address fault", Status.PAGE: "page fault", Status.PROTECTION: "protection fault"}


def entry(page, resident, frame, writable):
    return Entry(page, resident, frame, writable)


def request(address, access):
    return Request(address, Access.WRITE if access in ("W", "write") else Access.READ)


def table_file(case, name):
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        return [Entry(int(r["page"]), r["valid"] == "1", int(r["frame"]), r["writable"] == "1") for r in csv.DictReader(file)]


def trace_file(case, name):
    lines = (FILES / case / name).read_text(encoding="utf-8").split("\n")
    return [request(int(address, 0), access) for access, address in (line.split() for line in lines if line.strip())]


def answer(page_size, virtual_pages, frames, entries, requests):
    """One line per request, numbered from 1: `N. ok P` with the physical address P in decimal, or `N. <fault>`."""
    result = compute(ComputeInput(page_size, virtual_pages, frames, entries, requests), None)
    return [f"{n}. ok {address}" if status is Status.OK else f"{n}. {WORDS[status]}"
            for n, (status, address) in enumerate(zip(result.statuses, result.physical), 1)]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"[\s_]+", " ", line).lower() for line in got]
    for line, want in zip(got, expected):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every request is translated right"}
