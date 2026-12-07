"""Read-only, standard-library verifier. It never imports production task logic."""

import json
import re
from dataclasses import asdict, is_dataclass
from enum import Enum
from pathlib import Path


def plain(value):
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return plain(asdict(value))
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [plain(v) for v in value]
    return value


def result(valid, message, **details):
    return {"valid": valid, "score": float(valid), "message": message, "details": details}


def token_ok(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{32}", value) is not None


def task_problem(task):
    if not isinstance(task, dict) or set(task) != {"size", "fragments"}:
        return "malformed task"
    if type(task["size"]) is not int or not 0 <= task["size"] <= 24:
        return "size must be an integer from 0 to 24"
    if not isinstance(task["fragments"], list) or len(task["fragments"]) > 8:
        return "expected at most eight fragments"
    ids = []
    for f in task["fragments"]:
        if not isinstance(f, dict) or set(f) != {"id", "offset", "data_hex"}:
            return "malformed fragment"
        label, offset, text = f["id"], f["offset"], f["data_hex"]
        if not isinstance(label, str) or not 1 <= len(label) <= 40 or label in ids:
            return "fragment labels must be unique and 1 to 40 characters"
        ids.append(label)
        if (
            not isinstance(text, str)
            or len(text) > 32
            or len(text) % 2
            or any(c not in "0123456789abcdefABCDEF" for c in text)
        ):
            return "fragment data must be even-length hex of at most 16 bytes without whitespace"
        if type(offset) is not int or offset < 0 or offset + len(text) // 2 > task["size"]:
            return "fragment offset or length outside the file"
    return None


def pin_problem(task, pin):
    problem = task_problem(task)
    if problem:
        return problem
    if not isinstance(pin, dict) or set(pin) != {"task", "prior_runs"} or pin["task"] != task:
        return "missing or different pinned task"
    prior = pin["prior_runs"]
    if not isinstance(prior, list) or not all(token_ok(r) for r in prior) or len(prior) != len(set(prior)):
        return "invalid prior run list"
    return None


def report_problem(report):
    if not isinstance(report, dict) or set(report) != {"run", "task", "status", "cells", "missing", "conflicts"}:
        return "malformed reconstruction report"
    if not token_ok(report["run"]):
        return "invalid run token"
    problem = task_problem(report["task"])
    if problem:
        return problem
    if report["status"] not in ("complete", "incomplete", "conflict"):
        return "invalid reconstruction status"
    cells = report["cells"]
    if not isinstance(cells, list) or len(cells) != report["task"]["size"]:
        return "cells must contain exactly size entries"
    if any(type(v) is not int or not -2 <= v <= 255 for v in cells):
        return "cells must be integer byte values, -1 or -2"
    for name in ("missing", "conflicts"):
        ranges = report[name]
        if not isinstance(ranges, list) or len(ranges) > 24:
            return "malformed byte ranges"
        previous = -1
        for span in ranges:
            if not isinstance(span, dict) or set(span) != {"start", "end"}:
                return "malformed byte range"
            a, b = span["start"], span["end"]
            if type(a) is not int or type(b) is not int or not 0 <= a < b <= len(cells) or a <= previous:
                return "ranges must be ascending, separated, nonempty and within the file"
            previous = b
    return None


def expected(task):
    # Oracle queries every position against all originals and uses SETS of values.
    decoded = [(f["offset"], bytes.fromhex(f["data_hex"])) for f in task["fragments"]]
    cells = []
    for pos in range(task["size"]):
        options = {data[pos - offset] for offset, data in decoded if offset <= pos < offset + len(data)}
        cells.append(-1 if not options else next(iter(options)) if len(options) == 1 else -2)
    # Group selected positions using the invariant position - index is constant
    # within a contiguous run (different from the scripted solver's scan).
    groups = {}
    for label, sentinel in (("missing", -1), ("conflicts", -2)):
        positions = [i for i, v in enumerate(cells) if v == sentinel]
        buckets = {}
        for index, pos in enumerate(positions):
            buckets.setdefault(pos - index, []).append(pos)
        groups[label] = [{"start": items[0], "end": items[-1] + 1} for items in buckets.values()]
    status = "conflict" if groups["conflicts"] else "incomplete" if groups["missing"] else "complete"
    return {"status": status, "cells": cells, **groups}


def read_json(path):
    try:
        raw = Path(path).read_bytes()
        if len(raw) > 100000:
            return None, "oversized workspace file"
        return json.loads(raw.decode("utf-8")), None
    except (OSError, UnicodeError, ValueError, RecursionError):
        return None, "missing, unreadable or malformed workspace JSON"


def saved_problem(report, workspace):
    problem = report_problem(report)
    if problem:
        return problem
    directory = Path(workspace) / "reconstructions"
    saved, problem = read_json(directory / (report["run"] + ".json"))
    if problem:
        return problem
    problem = report_problem(saved)
    if problem:
        return problem
    if saved != report:
        return "submitted report differs from saved artifact"
    binary = directory / (report["run"] + ".bin")
    if report["status"] == "complete":
        if any(v < 0 for v in report["cells"]):
            return "complete output contains unresolved bytes"
        try:
            if binary.read_bytes() != bytes(report["cells"]):
                return "saved binary differs from proposed bytes"
        except OSError:
            return "complete output is missing its binary file"
    elif binary.exists():
        return "unresolved reconstruction must not produce a binary file"
    return None
