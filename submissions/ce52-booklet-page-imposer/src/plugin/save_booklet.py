import json
import re
from pathlib import Path

from slimconfig import build_output, plain_output

from contract import BookletOutput

from .common import save_json, task_dict


def save_booklet(value, workspace):
    data = plain_output(value)
    task_dict(value.task)
    run = data["run"]
    if not re.fullmatch(r"[0-9a-f]{32}", run):
        raise ValueError("invalid run token")
    read = json.loads((Path(workspace) / "booklets" / (run + ".read.json")).read_text(encoding="utf-8"))
    if read["run"] != run or read["task"] != data["task"]:
        raise ValueError("run belongs to another document")
    # Save exactly the assignments the agent proposed, including wrong ones.
    save_json(Path(workspace) / "booklets" / (run + ".json"), data)
    return build_output(data, BookletOutput)
