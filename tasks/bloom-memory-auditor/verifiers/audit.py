"""A case's audit from its starting files, using the student's memory.Memory, and the check of a run's answer.

The files are the explorer's: filter.bin, the filter's 128 bits as bloom.py saves them (one big-endian number),
actions.log, one event per line (`<date> <time> TRY <key> <outcome>` or `<date> <time> SKIP <key> <why>`), and,
when the person attached one, frontier.txt, the keys to check, one per line.
"""

import json
import re
from pathlib import Path

from memory import FILTER_BITS, Memory

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def tried(log):
    """The keys the log shows were really tried: those with a TRY line, whatever its outcome. A SKIP is no try."""
    keys = set()
    for line in log.splitlines():
        if line.strip():
            _date, _time, event, key, *_ = line.split()
            if event not in ("TRY", "SKIP"):
                raise ValueError(f"unknown event in {line!r}")
            if event == "TRY":
                keys.add(key)
    return frozenset(keys)


def memory(case, candidates=None):
    """Case ``case``'s Memory; ``candidates`` are the keys to check when the prompt names them, else frontier.txt's."""
    folder = FILES / case
    data = (folder / "filter.bin").read_bytes()
    if len(data) != FILTER_BITS // 8:
        raise ValueError("filter.bin is not 16 bytes")
    if candidates is None:
        candidates = (folder / "frontier.txt").read_text(encoding="utf-8").split()
    log = (folder / "actions.log").read_text(encoding="utf-8")
    return Memory(tried(log), int.from_bytes(data, "big"), tuple(sorted(set(candidates))))


def audit(case, candidates=None):
    """The skill's answer lines for case ``case``."""
    found = memory(case, candidates)
    positives, negatives = found.false_positives(), found.false_negatives()
    return [
        f"False positives: {', '.join(positives) or 'none'}",
        f"False negatives: {', '.join(negatives) or 'none'}",
        f"Corrupted: {'yes' if negatives else 'no'}",
    ]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected)}"}
    for line, want in zip(lines, expected):
        if re.sub(r"\s*,\s*", ", ", re.sub(r"\s*:\s*", ": ", line, count=1)) != want:
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    return {"correct": True, "reason": "the audit is right"}
