"""A case's answer lines, computed by the student's reference_audit over the case's Markdown file, and the check of
a run's answer."""

import json
import re
from pathlib import Path

from contract import AuditInput
from reference import reference_audit

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def answer(case, name):
    """One line per Python block, in document order: `L: ok`, `L: syntax error on line M`, `L: not closed`, or
    `L: not closed, syntax error on line M`, where L is the opening fence's line and M the document line of the
    error."""
    markdown = (FILES / case / name).read_bytes().decode("utf-8")
    found = []
    for block in reference_audit(AuditInput(markdown), None).blocks:
        problems = [] if block.closed else ["not closed"]
        if not block.valid:
            problems.append(f"syntax error on line {block.line + int(re.match(r'line (\d+)', block.error)[1])}")
        found.append(f"{block.line}: {', '.join(problems) or 'ok'}")
    return found or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s+", " ", line).lower() for line in got]
    for line, want in zip(got, expected):
        if line != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "every Python block is reported right"}
