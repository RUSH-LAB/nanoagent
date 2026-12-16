"""A case's audit from its starting files, read with the person's own filter code, and the check of a run's answer.

The files are the explorer's: bloom.py, the code that writes and reads the filter (its hashing, size and byte order),
filter.bin, the filter as that code saves it, actions.log, one event per line (`<date> <time> TRY <key> <outcome>` or
`<date> <time> SKIP <key> <why>`), and, when the person attached one, frontier.txt, the keys to check, one per line.
"""

import json
import re
import types
from pathlib import Path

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


def bloom_code(folder):
    """The case's bloom.py, run as a module of its own: the filter is read with the person's own code. It is compiled
    from its text, so no bytecode cache is written into the case's files."""
    path = folder / "bloom.py"
    module = types.ModuleType(f"bloom_{folder.name}")
    exec(compile(path.read_text(encoding="utf-8"), path, "exec"), module.__dict__)
    return module


def audit(case, candidates=None, extra=()):
    """The skill's answer lines for case ``case``; ``candidates`` are the keys to check when the prompt names them,
    else frontier.txt's, and ``extra`` the keys the prompt names on top of frontier.txt's."""
    folder = FILES / case
    snapshot = bloom_code(folder).Bloom.load(folder / "filter.bin")
    if candidates is None:
        candidates = (folder / "frontier.txt").read_text(encoding="utf-8").split()
    done = tried((folder / "actions.log").read_text(encoding="utf-8"))
    keys = sorted({*candidates, *extra})
    positives = [key for key in keys if key in snapshot and key not in done]
    negatives = [key for key in keys if key not in snapshot and key in done]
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
