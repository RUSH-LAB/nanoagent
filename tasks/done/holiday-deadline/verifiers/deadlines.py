"""The shared solver and check of holiday-deadline: the deadline counted by the submission's days.py over the holidays
Nager.Date gave for the case (holidays.json, saved once by the task's generator), for the start's year and the next."""

import json
import re
from pathlib import Path

from days import applies, deadline, parse

FACTS = json.loads((Path(__file__).resolve().parent / "holidays.json").read_text(encoding="utf-8"))


def expected(country: str, region: str, start: str, business_days: int) -> list[str]:
    year = parse(start)[0]
    closed = {h["date"] for y in (year, year + 1) for h in FACTS[f"{country} {y}"]
              if applies(h["types"], h["nationwide"], h["regions"], region)}
    day, skipped = deadline(start, business_days, closed)
    return [f"Deadline: {day}", f"Holidays skipped: {', '.join(skipped) or 'none'}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_deadline(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "the deadline and the holidays skipped"}
