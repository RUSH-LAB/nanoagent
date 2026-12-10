"""The shared check of schema-mapper: EXPECTED is computed by the solver (columns.py) from the case's own export,
read from use-cases/files/, and the agent's <answer> lines must equal it, line for line in the file's order."""

import json
import re
from pathlib import Path

from columns import mapping

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def expected(case_file: str) -> list[str]:
    """The answer for the export at use-cases/files/<case_file>."""
    return mapping(FILES / case_file)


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
