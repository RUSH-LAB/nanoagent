"""The shared solver and check of schema-mapper: the export in the case's CSV is the submission's export for its
case number; each column's field is what its generator planned and its careful_reading confirms."""

import json
import re
from pathlib import Path

from generator import careful_reading, case, value_fits


def expected(number: int) -> list[str]:
    lines = []
    for column in case(number).columns:
        if careful_reading(column.header_fits, value_fits(column.kind)) != frozenset({column.target}):
            raise ValueError(f"case {number}: {column.header!r} is not decided")
        lines.append(f"{column.header}: {column.target.value}")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_mapping(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every column's field, in the export's order"}
