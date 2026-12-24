import json
import re
from pathlib import Path

from slimconfig import plain_output

BLANK = "__BLANK__"


def task_dict(value):
    task = plain_output(value)
    pages = task["pages"]
    if not isinstance(pages, list) or len(pages) > 32:
        raise ValueError("pages must be a list of 0 to 32 IDs")
    if any(not isinstance(page, str) or not page.strip() or len(page) > 40 or page == BLANK for page in pages):
        raise ValueError("IDs must be nonempty strings up to 40 characters; __BLANK__ is reserved")
    if len(set(pages)) != len(pages):
        raise ValueError("page IDs must be unique")
    return task


def prior_runs(workspace):
    return sorted(
        p.name.removesuffix(".read.json")
        for p in (Path(workspace) / "booklets").glob("*.read.json")
        if re.fullmatch(r"[0-9a-f]{32}\.read\.json", p.name)
    )


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
