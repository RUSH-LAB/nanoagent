"""Compute the answer from the case's original event exports, not the run's workspace."""

import csv
import json
import re
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

CASES = Path(__file__).resolve().parents[1] / "use-cases"
TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?"
    r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)


def expected(case: str, first: str, last: str) -> list[str]:
    start, end = date.fromisoformat(first), date.fromisoformat(last)
    if end < start:
        raise ValueError(f"{case}: reversed reporting window")
    users = {start + timedelta(days=n): set() for n in range((end - start).days + 1)}
    files = json.loads((CASES / f"{case}.json").read_text(encoding="utf-8"))["files"]
    for stored in files.values():
        with (CASES.parent / stored).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader, None) != ["timestamp", "user_id"]:
                raise ValueError(f"{stored}: expected timestamp,user_id header")
            for row in reader:
                if len(row) != 2 or not (user := row[1].strip()) or not TIMESTAMP.fullmatch(row[0]):
                    continue
                try:
                    day = datetime.fromisoformat(row[0]).astimezone(UTC).date()
                except (ValueError, OverflowError):
                    continue
                if day in users:
                    users[day].add(user)
    return [f"{day}: {len(ids)}" for day, ids in users.items()]


def check_answer(run, expected_lines: list[str]) -> dict:
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    reply = next((e["content"] for e in reversed(entries) if e["type"] == "assistant_message"), "")
    blocks = re.findall(r"^\s*<answer>[ \t]*\r?\n(.*?)^\s*</answer>[ \t]*\r?$", reply, re.M | re.S)
    if not blocks:
        return {"correct": False, "reason": "No answer block in the final reply."}
    lines = [line.strip() for line in blocks[-1].splitlines() if line.strip()]
    for got, want in zip(lines, expected_lines):
        if [part.strip() for part in got.split(":")] != want.split(": "):
            return {"correct": False, "reason": f"Got {got!r}, expected {want!r}."}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"Expected {len(expected_lines)} daily rows, got {len(lines)}."}
    return {"correct": True, "reason": "Every daily count matches the exports."}
