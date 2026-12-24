"""What every tonylexfi-facility-link verifier shares: the facility master and the incoming feed exports read into the
student's records, the student's rules.expected as the links, the answer's lines, and the check of the final reply."""

import csv
import json
import re
from pathlib import Path
from types import SimpleNamespace

from rules import expected

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def records(path, id_column):
    with open(path, newline="", encoding="utf-8") as handle:
        return [SimpleNamespace(id=row[id_column], site_key=row["CCN"], name_key=row["Name Key"],
                                address_key=row["Address Key"], zip_code=row["ZIP"]) for row in csv.DictReader(handle)]


def link_lines(case):
    """One line per incoming record, by record id: 'RECORD FACILITY', 'RECORD ambiguous' or 'RECORD unmatched'."""
    data = SimpleNamespace(registry=records(FILES / case / "facility_master.csv", "Facility ID"),
                           incoming=records(FILES / case / "incoming_feed.csv", "Record ID"))
    return [f"{row['record_id']} {row['facility_id'] or row['method']}" for row in expected(data)["rows"]]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_links(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for i, want in enumerate(expected_lines):
        got = lines[i] if i < len(lines) else "nothing"
        if got != want:
            return {"correct": False, "reason": f"line {i + 1} of the answer is {got} where it should be {want}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines {lines[len(expected_lines):]}"}
    return {"correct": True, "reason": "every incoming record is linked or left alone as the rules say"}
