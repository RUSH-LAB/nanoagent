from pathlib import Path
from uuid import uuid4

from slimconfig import build_output

from contract import ReadOutput

from .common import load_grid, save_json, task_dict


def read_level(value, workspace):
    task = task_dict(value)
    data = {"run": uuid4().hex, "task": task, "grid": load_grid(task)}
    save_json(Path(workspace) / "replays" / (data["run"] + ".read.json"), data)
    return build_output(data, ReadOutput)
