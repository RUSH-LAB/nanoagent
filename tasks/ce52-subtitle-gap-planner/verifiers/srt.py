"""A subtitle file repaired with the student's checks.expected (shift, clip to the video, minimum gap), and the check.

A cue's id is its number in the original file. The repaired file keeps the retained cues in file order, numbered
from 1; the answer lists the original numbers of the dropped cues.
"""

import json
import re
from pathlib import Path

from checks import expected as repair

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
TIME = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})")
ARROW = re.compile(r"(\S+) --> (\S+)")


def ms(text: str) -> int:
    h, m, s, f = (int(part) for part in TIME.fullmatch(text).groups())
    return ((h * 60 + m) * 60 + s) * 1000 + f


def stamp(value: int) -> str:
    return f"{value // 3600000:02d}:{value // 60000 % 60:02d}:{value // 1000 % 60:02d},{value % 1000:03d}"


def blocks(text: str) -> list[list[str]]:
    """The file's cue blocks, each its lines, split at blank lines."""
    text = text.lstrip("﻿").replace("\r\n", "\n")
    return [[line.rstrip() for line in block.split("\n")] for block in re.split(r"\n\s*\n", text.strip()) if block.strip()]


def cues(case: str, name: str) -> list[dict]:
    """The original file's cues as the student's records: id (its number), start_ms, end_ms and text."""
    made = []
    for block in blocks((CASES / case / name).read_text(encoding="utf-8")):
        start, end = ARROW.fullmatch(block[1]).groups()
        made.append({"id": block[0], "start_ms": ms(start), "end_ms": ms(end), "text": "\n".join(block[2:])})
    return made


def expected(case: str, name: str, offset_ms: int, duration_ms: int, gap_ms: int) -> dict:
    """The answer's line and the repaired file, saved as <stem>.fixed.srt."""
    task = {"case_id": "tutorial", "offset_ms": offset_ms, "duration_ms": duration_ms, "gap_ms": gap_ms}
    _, retained, dropped = repair(task, cues(case, name))
    body = "\n".join(f"{number}\n{stamp(cue['start_ms'])} --> {stamp(cue['end_ms'])}\n{cue['text']}\n" for number, cue in enumerate(retained, 1))
    fixed = name.removesuffix(".srt") + ".fixed.srt"
    return {"answer": [f"Dropped: {', '.join(dropped) or 'none'}"], "files": {fixed: body}}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_repair(run, case: str, name: str, expected: dict) -> dict:
    original = Path(run) / "workspace" / name
    if not original.is_file() or original.read_bytes() != (CASES / case / name).read_bytes():
        return {"correct": False, "reason": f"{name}, the original, is changed or gone"}
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    if got != expected["answer"]:
        return {"correct": False, "reason": f"the answer is {got}, not {expected['answer']}"}
    for name, text in expected["files"].items():
        path = Path(run) / "workspace" / name
        if not path.is_file():
            return {"correct": False, "reason": f"there is no {name}"}
        mine, want = blocks(path.read_text(encoding="utf-8")), blocks(text)
        for index, (a, b) in enumerate(zip(mine, want), 1):
            if a != b:
                return {"correct": False, "reason": f"cue {index} of {name} is {' / '.join(a)}, not {' / '.join(b)}"}
        if len(mine) != len(want):
            return {"correct": False, "reason": f"{name} has {len(mine)} cues, not {len(want)}"}
    return {"correct": True, "reason": "the dropped cues and the repaired file are right"}
