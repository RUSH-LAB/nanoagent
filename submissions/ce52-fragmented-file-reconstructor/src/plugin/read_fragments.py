from pathlib import Path
from uuid import uuid4

from slimconfig import build_output

from contract import ReadOutput

from .common import save_json, task_dict


def read_fragments(value, workspace):
    data = {"run": uuid4().hex, "task": task_dict(value)}
    save_json(Path(workspace) / "reconstructions" / (data["run"] + ".read.json"), data)
    return build_output(data, ReadOutput)
