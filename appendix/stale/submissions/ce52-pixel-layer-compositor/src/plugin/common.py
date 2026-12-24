import json
import re
from pathlib import Path

from slimconfig import plain_output


def task_dict(value):
    task = plain_output(value)
    if task["case_id"] not in ("tutorial", "clipping", "stacked", "empty"):
        raise ValueError("unknown fixture")
    if task["order"] not in ("forward", "reverse") or task["background"] not in (".", "R", "G", "B", "Y"):
        raise ValueError("invalid order or background")
    return task


def load_scene(task):
    return json.loads((Path(__file__).parent / "data" / (task["case_id"] + ".json")).read_text(encoding="utf-8"))


def prior_runs(workspace):
    return sorted(
        p.name.removesuffix(".read.json")
        for p in (Path(workspace) / "canvases").glob("*.read.json")
        if re.fullmatch(r"[0-9a-f]{32}\.read\.json", p.name)
    )


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
