import json
import re
from pathlib import Path

from slimconfig import plain_output


def task_dict(value):
    task = plain_output(value)
    if task["case_id"] not in ("tutorial", "doors", "boundary"):
        raise ValueError("unknown level")
    if len(task["actions"]) > 24 or any(a not in ("U", "D", "L", "R", "W") for a in task["actions"]):
        raise ValueError("expected at most 24 U/D/L/R/W actions")
    return task


def load_grid(task):
    return json.loads((Path(__file__).parent / "data" / (task["case_id"] + ".json")).read_text(encoding="utf-8"))[
        "grid"
    ]


def prior_runs(workspace):
    return sorted(
        p.name[:-10]
        for p in (Path(workspace) / "replays").glob("*.read.json")
        if re.fullmatch(r"[0-9a-f]{32}\.read\.json", p.name)
    )


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
