from pathlib import Path

from . import pin_canvas
from .checks import COLORS, plain, read_json, result, task_problem, token_ok


def verify_input(value):
    return pin_canvas.verify_input(value)


def verify_output(input_value, output_value, workspace):
    task, read = plain(input_value), plain(output_value)
    problem = task_problem(task)
    if problem:
        return result(False, problem)
    if not isinstance(read, dict) or set(read) != {"run", "task", "width", "height", "layers"}:
        return result(False, "malformed layer read")
    if not token_ok(read["run"]) or read["task"] != task:
        return result(False, "read task or run differs")
    if any(type(read[k]) is not int or not 1 <= read[k] <= 8 for k in ("width", "height")):
        return result(False, "invalid canvas dimensions")
    if not isinstance(read["layers"], list) or len(read["layers"]) > 8:
        return result(False, "malformed layer list")
    ids = []
    for layer in read["layers"]:
        if not isinstance(layer, dict) or set(layer) != {"id", "x0", "x1", "y0", "y1", "color"}:
            return result(False, "malformed clipped rectangle")
        if not isinstance(layer["id"], str) or not layer["id"] or layer["id"] in ids or layer["color"] not in COLORS:
            return result(False, "invalid rectangle ID or color")
        if any(type(layer[k]) is not int for k in ("x0", "x1", "y0", "y1")):
            return result(False, "noninteger clipped boundaries")
        if (
            not 0 <= layer["x0"] <= layer["x1"] <= read["width"]
            or not 0 <= layer["y0"] <= layer["y1"] <= read["height"]
        ):
            return result(False, "clipped boundaries out of range")
        ids.append(layer["id"])
    saved, problem = read_json(Path(workspace) / "canvases" / (read["run"] + ".read.json"))
    return result(not problem and saved == read, problem or "layer receipt comparison")
