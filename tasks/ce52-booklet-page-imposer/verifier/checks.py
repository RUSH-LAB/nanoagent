import json
import re
from collections import deque
from dataclasses import asdict, is_dataclass
from enum import Enum
from pathlib import Path

BLANK = "__BLANK__"
FIELDS = ("front_left", "front_right", "back_left", "back_right")


def result(valid, message, **details):
    return {"valid": valid, "score": float(valid), "message": message, "details": details}


def plain(value):
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return plain(asdict(value))
    if isinstance(value, dict):
        return {key: plain(item) for key, item in value.items()}
    if isinstance(value, list):
        return [plain(item) for item in value]
    return value


def token_ok(run):
    return isinstance(run, str) and re.fullmatch(r"[0-9a-f]{32}", run) is not None


def task_problem(task):
    if not isinstance(task, dict) or set(task) != {"pages"}:
        return "malformed document task"
    pages = task["pages"]
    if not isinstance(pages, list) or len(pages) > 32:
        return "pages must be a list of 0 to 32 IDs"
    if any(not isinstance(p, str) or not p.strip() or len(p) > 40 or p == BLANK for p in pages):
        return "invalid or reserved page ID"
    if len(pages) != len(set(pages)):
        return "duplicate page IDs"
    return None


def pin_problem(task, pin):
    problem = task_problem(task)
    if problem:
        return problem
    if not isinstance(pin, dict) or set(pin) != {"task", "prior_runs"}:
        return "missing or malformed pinned reference"
    if pin["task"] != task:
        return "reference document differs"
    runs = pin["prior_runs"]
    if not isinstance(runs, list) or not all(token_ok(run) for run in runs) or len(set(runs)) != len(runs):
        return "prior_runs must contain distinct run tokens"
    return None


def padded_pages(task):
    pages = list(task["pages"])
    while len(pages) % 4:
        pages.append(BLANK)
    return pages


def expected_sheets(task):
    # Peel actual labels from the opposite ends, outside sheet first. The tool
    # only pads and counts; this is the only fold rule in the shipped code. Tests
    # check it against handwritten plans and a separate arithmetic version.
    remaining = deque(padded_pages(task))
    sheets = []
    while remaining:
        left_front = remaining.pop()
        right_front = remaining.popleft()
        left_back = remaining.popleft()
        right_back = remaining.pop()
        sheets.append(
            {
                "sheet": len(sheets) + 1,
                "front_left": left_front,
                "front_right": right_front,
                "back_left": left_back,
                "back_right": right_back,
            }
        )
    return sheets


def expected_read(task, run):
    padded = padded_pages(task)
    return {"run": run, "task": task, "padded_pages": padded, "sheet_count": len(padded) // 4}


def read_json(path):
    path = Path(path)
    if not path.is_file():
        return None, "missing workspace file"
    try:
        text = path.read_text(encoding="utf-8")
        if len(text) > 100000:
            return None, "oversized workspace file"
        return json.loads(text), None
    except (ValueError, UnicodeError, OSError):
        return None, "malformed or unreadable JSON"


def report_problem(report):
    if not isinstance(report, dict) or set(report) != {"run", "task", "sheets"}:
        return "malformed booklet report"
    if not token_ok(report["run"]):
        return "invalid run token"
    problem = task_problem(report["task"])
    if problem:
        return problem
    sheets = report["sheets"]
    if not isinstance(sheets, list) or len(sheets) > 8:
        return "sheets must be a list of at most eight entries"
    for sheet in sheets:
        if not isinstance(sheet, dict) or set(sheet) != {"sheet", *FIELDS}:
            return "malformed sheet"
        if type(sheet["sheet"]) is not int or not 1 <= sheet["sheet"] <= 8:
            return "invalid sheet number"
        if any(not isinstance(sheet[f], str) or not sheet[f].strip() or len(sheet[f]) > 40 for f in FIELDS):
            return "invalid sheet page ID"
    return None


def saved_problem(report, workspace):
    problem = report_problem(report)
    if problem:
        return problem
    saved, problem = read_json(Path(workspace) / "booklets" / (report["run"] + ".json"))
    if problem:
        return problem
    problem = report_problem(saved)
    if problem:
        return problem
    if saved != report:
        return "submission differs from saved printing plan"
    return None
