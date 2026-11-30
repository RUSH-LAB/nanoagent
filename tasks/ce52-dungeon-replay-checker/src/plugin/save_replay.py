import json
import re
from pathlib import Path

from slimconfig import build_output, plain_output

from contract import ReplayOutput

from .common import save_json, task_dict


def save_replay(value, workspace):
    data = plain_output(value)
    task_dict(value.task)
    run = data["run"]
    if re.fullmatch(r"[0-9a-f]{32}", run) is None:
        raise ValueError("invalid run token")
    receipt = json.loads((Path(workspace) / "replays" / (run + ".read.json")).read_text(encoding="utf-8"))
    if receipt["run"] != run or receipt["task"] != data["task"]:
        raise ValueError("run belongs to a different task")
    # Persist the proposal exactly; do not replay actions or correct its state.
    save_json(Path(workspace) / "replays" / (run + ".json"), data)
    return build_output(data, ReplayOutput)
