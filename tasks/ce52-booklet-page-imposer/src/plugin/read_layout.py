from pathlib import Path
from uuid import uuid4

from slimconfig import build_output

from contract import ReadOutput

from .common import BLANK, save_json, task_dict


def read_layout(value, workspace):
    task = task_dict(value)
    pages = task["pages"]
    count = (len(pages) + 3) // 4 * 4
    padded = pages + [BLANK] * (count - len(pages))
    run = uuid4().hex
    data = {"run": run, "task": task, "padded_pages": padded, "sheet_count": count // 4}
    save_json(Path(workspace) / "booklets" / (run + ".read.json"), data)
    return build_output(data, ReadOutput)
