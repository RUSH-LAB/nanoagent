"""The shared solver and check of identifier-validator: each identifier validated by the submission's
validate_identifier, written as the skill's four lines or as a row of results.csv."""

import csv
import io
import json
import re
from pathlib import Path

from contract import ValidateInput
from validate_identifier import validate_identifier

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
KIND = {"IBAN": "iban", "ISBN": "isbn13"}


def fields(kind: str, value: str) -> list[str]:
    result = validate_identifier(ValidateInput(kind, value))
    return [result.normalized, "yes" if result.valid else "no", result.reason or "none", result.computed_check or "none"]


def lines(kind: str, value: str) -> list[str]:
    normalized, valid, reason, check = fields(kind, value)
    return [f"Normalized: {normalized}", f"Valid: {valid}", f"Reason: {reason}", f"Check: {check}"]


def results(case: str, sheet: str) -> dict[str, str]:
    """results.csv for every row of the case's sheet, in order."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["normalized", "valid", "reason", "check"])
    with (FILES / case / sheet).open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            writer.writerow(fields(KIND[row["Type"]], row["Identifier"]))
    return {"results.csv": out.getvalue()}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def compare(got: list[str], want: list[str], what: str) -> dict:
    for line, right in zip(got, want):
        if line != right:
            return {"correct": False, "reason": f"{what} has {line!r} where {right!r} belongs"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"{what} has {len(got)} lines, not {len(want)}"}
    return {"correct": True, "reason": f"{what} matches"}


def check_lines(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    return compare(got, expected, "the answer")


def check_files(run, expected: dict[str, str]) -> dict:
    path = Path(run) / "workspace" / "results.csv"
    if not path.is_file():
        return {"correct": False, "reason": "no results.csv in the workspace"}
    got = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    return compare(got, expected["results.csv"].splitlines(), "results.csv")
