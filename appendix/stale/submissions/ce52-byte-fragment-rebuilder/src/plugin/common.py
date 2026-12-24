import json
import re
from pathlib import Path

from slimconfig import plain_output


def task_dict(value):
    task = plain_output(value)
    if type(task["size"]) is not int or not 0 <= task["size"] <= 24:
        raise ValueError("size must be an integer from 0 to 24")
    if len(task["fragments"]) > 8:
        raise ValueError("at most eight fragments")
    seen = set()
    for f in task["fragments"]:
        if not f["id"] or len(f["id"]) > 40 or f["id"] in seen:
            raise ValueError("fragment labels must be unique, nonempty and at most 40 characters")
        seen.add(f["id"])
        if len(f["data_hex"]) > 32 or re.fullmatch(r"(?:[0-9a-fA-F]{2})*", f["data_hex"]) is None:
            raise ValueError("fragment data must contain at most 16 hex bytes, without whitespace")
        if type(f["offset"]) is not int or not 0 <= f["offset"] <= task["size"]:
            raise ValueError("invalid byte offset")
        if f["offset"] + len(f["data_hex"]) // 2 > task["size"]:
            raise ValueError("fragment exceeds file boundary")
    return task


def prior_runs(workspace):
    return sorted(
        p.name[:-10]
        for p in (Path(workspace) / "reconstructions").glob("*.read.json")
        if re.fullmatch(r"[0-9a-f]{32}\.read\.json", p.name)
    )


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
