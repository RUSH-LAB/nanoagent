import json
import re
from dataclasses import asdict, is_dataclass
from enum import Enum
from pathlib import Path

COLORS = (".", "R", "G", "B", "Y")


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
    if not isinstance(task, dict) or set(task) != {"case_id", "order", "background"}:
        return "malformed task"
    if task["case_id"] not in ("tutorial", "clipping", "stacked", "empty"):
        return "unknown fixture"
    if task["order"] not in ("forward", "reverse") or task["background"] not in COLORS:
        return "invalid paint order or background"
    return None


def scene_problem(scene):
    if not isinstance(scene, dict) or set(scene) != {"width", "height", "layers"}:
        return "malformed scene"
    for key in ("width", "height"):
        if type(scene[key]) is not int or not 1 <= scene[key] <= 8:
            return "canvas dimensions must be integers from 1 to 8"
    layers = scene["layers"]
    if not isinstance(layers, list) or len(layers) > 8:
        return "layers must be a list of at most eight rectangles"
    ids = []
    for layer in layers:
        if not isinstance(layer, dict) or set(layer) != {"id", "x", "y", "width", "height", "color"}:
            return "malformed rectangle"
        if not isinstance(layer["id"], str) or not layer["id"] or layer["id"] in ids:
            return "rectangle IDs must be nonempty and unique"
        if layer["color"] not in COLORS:
            return "unknown rectangle color"
        if any(type(layer[key]) is not int for key in ("x", "y", "width", "height")):
            return "rectangle coordinates and sizes must be integers"
        if not -16 <= layer["x"] <= 16 or not -16 <= layer["y"] <= 16:
            return "rectangle coordinates outside supported range"
        if not 1 <= layer["width"] <= 16 or not 1 <= layer["height"] <= 16:
            return "rectangle dimensions outside supported range"
        ids.append(layer["id"])
    return None


def pin_problem(task, pin):
    problem = task_problem(task)
    if problem:
        return problem
    if not isinstance(pin, dict) or set(pin) != {"task", "scene", "prior_runs"}:
        return "missing or malformed pinned reference"
    if pin["task"] != task:
        return "pinned task differs"
    problem = scene_problem(pin["scene"])
    if problem:
        return problem
    prior = pin["prior_runs"]
    if not isinstance(prior, list) or not all(token_ok(run) for run in prior) or len(prior) != len(set(prior)):
        return "prior_runs must contain distinct run tokens"
    return None


def expected_grid(task, scene):
    # Independent cell-oriented oracle. It uses original rectangles, not clipped
    # tool outputs, and selects the topmost covering rectangle for every cell.
    ordered = scene["layers"] if task["order"] == "forward" else list(reversed(scene["layers"]))
    grid = []
    for y in range(scene["height"]):
        row = []
        for x in range(scene["width"]):
            color = task["background"]
            for layer in reversed(ordered):
                if layer["x"] <= x < layer["x"] + layer["width"] and layer["y"] <= y < layer["y"] + layer["height"]:
                    color = layer["color"]
                    break
            row.append(color)
        grid.append(row)
    return grid


def expected_read(task, scene, run):
    ordered = scene["layers"][:: 1 if task["order"] == "forward" else -1]
    layers = []
    for layer in ordered:
        xs = [sorted([0, layer["x"] + delta, scene["width"]])[1] for delta in (0, layer["width"])]
        ys = [sorted([0, layer["y"] + delta, scene["height"]])[1] for delta in (0, layer["height"])]
        layers.append({"id": layer["id"], "x0": xs[0], "x1": xs[1], "y0": ys[0], "y1": ys[1], "color": layer["color"]})
    return {"run": run, "task": task, "width": scene["width"], "height": scene["height"], "layers": layers}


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
    if not isinstance(report, dict) or set(report) != {"run", "task", "grid"}:
        return "malformed canvas report"
    if not token_ok(report["run"]):
        return "invalid run token"
    problem = task_problem(report["task"])
    if problem:
        return problem
    grid = report["grid"]
    if not isinstance(grid, list) or not 1 <= len(grid) <= 8:
        return "grid must contain 1 to 8 rows"
    if any(not isinstance(row, list) or not 1 <= len(row) <= 8 for row in grid):
        return "grid rows must contain 1 to 8 colors"
    if any(not isinstance(color, str) or color not in COLORS for row in grid for color in row):
        return "grid contains an invalid color"
    return None


def saved_problem(report, workspace):
    problem = report_problem(report)
    if problem:
        return problem
    saved, problem = read_json(Path(workspace) / "canvases" / (report["run"] + ".json"))
    if problem:
        return problem
    problem = report_problem(saved)
    if problem:
        return problem
    if saved != report:
        return "submitted grid differs from saved artifact"
    return None
