import json
import re
from pathlib import Path

from slimconfig import build_output, plain_output

from contract import CanvasOutput

from .common import save_json, task_dict


def save_canvas(value, workspace):
    data = plain_output(value)
    task_dict(value.task)
    run = data["run"]
    if not re.fullmatch(r"[0-9a-f]{32}", run):
        raise ValueError("invalid run token")
    read = json.loads((Path(workspace) / "canvases" / (run + ".read.json")).read_text(encoding="utf-8"))
    if read["task"] != data["task"] or read["run"] != run:
        raise ValueError("run belongs to another task")
    # Save the proposal without calculating or correcting its pixel choices.
    save_json(Path(workspace) / "canvases" / (run + ".json"), data)
    return build_output(data, CanvasOutput)
