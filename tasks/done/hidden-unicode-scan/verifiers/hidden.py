"""What every hidden-unicode-scan verifier checks: the final reply's last <answer> block holds one "line:column
U+XXXX category" line per hidden character in document order, then one "Message: <text>" line per run of tag
characters that spells something, or "none", as SKILL.md states. The scan is the student's (scan.py)."""

import json
import re
from pathlib import Path

from scan import scan

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def answer(case, name):
    """EXPECTED: the answer's lines for the case's document."""
    findings, messages = scan((FILES / case / name).read_text(encoding="utf-8").split("\n"))
    lines = [f"{line}:{column} {codepoint} {category}" for line, column, codepoint, category in findings]
    return [*lines, *[f"Message: {message}" for message in messages]] or ["none"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, case, name):
    """Whether the answer's lines are exactly the findings and messages, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(case, name)
    got = [" ".join(line.split()) for line in lines]
    extra = [line for line in got if line not in want]
    if extra:
        return {"correct": False, "reason": f"the answer has {extra[0]!r}, which is not a finding; the answer is {want!r}"}
    missing = [line for line in want if line not in got]
    if missing:
        return {"correct": False, "reason": f"the answer misses {missing[0]!r}; the answer is {want!r}"}
    if got != want:
        return {"correct": False, "reason": f"the lines are not each once in document order: {got!r}, not {want!r}"}
    return {"correct": True, "reason": f"the answer is exactly {want!r}"}
