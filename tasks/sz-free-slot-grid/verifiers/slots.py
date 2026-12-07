"""What every sz-free-slot-grid verifier checks: the final reply's last <answer> block lists every open meeting slot,
one "HH:MM-HH:MM" line each in start order, then "Total: N", as SKILL.md states. The rules are the student's
(submissions/sz-free-slot-grid/verifier/operation.py, expected): starts at the window's start plus whole steps, a
slot must end by the window's end, intervals are half-open, and a zero-length block blocks nothing."""

import json
import re
from pathlib import Path


def minutes(clock):
    hours, mins = clock.split(":")
    return int(hours) * 60 + int(mins)


def clock(value):
    return f"{value // 60:02d}:{value % 60:02d}"


def expected(window, length, step, blocked):
    """The student's expected(): every (start, end) slot, with times as "H:MM" strings."""
    window_start, window_end = map(minutes, window)
    occupied = set()
    for start, end in blocked:
        occupied.update(range(minutes(start), minutes(end)))
    rows = []
    for start in range(window_start, window_end + 1):
        end = start + length
        if (start - window_start) % step == 0 and end <= window_end and not occupied.intersection(range(start, end)):
            rows.append((start, end))
    return rows


def answer(window, length, step, blocked):
    """EXPECTED: one "HH:MM-HH:MM" line per slot, then "Total: N"."""
    rows = expected(window, length, step, blocked)
    return [f"{clock(start)}-{clock(end)}" for start, end in rows] + [f"Total: {len(rows)}"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def normal(line):
    """A slot line with hours zero-padded and no spaces round the dash; a total line with single spaces."""
    found = re.fullmatch(r"(\d{1,2}):(\d{2})\s*[-–]\s*(\d{1,2}):(\d{2})", line)
    if found:
        h1, m1, h2, m2 = found.groups()
        return f"{int(h1):02d}:{m1}-{int(h2):02d}:{m2}"
    return " ".join(line.split())


def check_answer(run, expected_lines):
    """Whether the answer's lines are exactly the slots in start order and the total."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [normal(line) for line in lines]
    if got != expected_lines:
        return {"correct": False, "reason": f"the answer is {got!r}, not {expected_lines!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected_lines!r}"}
