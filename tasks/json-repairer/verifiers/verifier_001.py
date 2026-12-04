"""Use case 001 of json-repairer: does repaired.json hold exactly the original data as strict JSON?

repaired.json must parse as strict JSON (no NaN or Infinity, no key twice in one object) and equal EXPECTED,
key order and formatting aside, with every value of the same type (1 is not 1.0, "true" is not true).
"""

import json
from pathlib import Path

EXPECTED = '{"name": "orbit-notes", "version": "2.4.1", "debug": false, "port": 8080, "timeout_seconds": 30.0, "retry": {"attempts": 3, "backoff": 1.5, "max_delay": 60}, "features": ["sync", "offline", "dark-mode"], "database": {"host": "db.internal.example", "replicas": [], "options": {}}, "homepage": "https://orbit-notes.example.com/docs//latest", "log_format": "[{time}] {level}: {message}", "proxy": null}'


def check(run):
    path = Path(run) / "workspace" / "repaired.json"
    if not path.is_file():
        return {"correct": False, "reason": "there is no repaired.json"}

    def no_constant(name):
        raise ValueError(f"{name} is not strict JSON")

    def no_duplicates(pairs):
        keys = [key for key, _ in pairs]
        if len(keys) != len(set(keys)):
            raise ValueError(f"a key appears twice in one object: {keys}")
        return dict(pairs)

    def same(got, want, where):
        if type(got) is not type(want):
            return f"{where} is {got!r}, not {want!r}"
        if isinstance(want, dict):
            if sorted(got) != sorted(want):
                return f"{where} has the keys {sorted(got)}, not {sorted(want)}"
            return next((problem for key in want if (problem := same(got[key], want[key], f"{where}.{key}"))), "")
        if isinstance(want, list):
            if len(got) != len(want):
                return f"{where} has {len(got)} items, not {len(want)}"
            return next((problem for index, item in enumerate(want) if (problem := same(got[index], item, f"{where}[{index}]"))), "")
        return "" if got == want else f"{where} is {got!r}, not {want!r}"

    try:
        repaired = json.loads(path.read_text(encoding="utf-8"), parse_constant=no_constant, object_pairs_hook=no_duplicates)
    except (UnicodeDecodeError, ValueError) as error:
        return {"correct": False, "reason": f"repaired.json is not strict JSON: {error}"}
    problem = same(repaired, json.loads(EXPECTED), "the document")
    if problem:
        return {"correct": False, "reason": problem}
    return {"correct": True, "reason": "repaired.json holds exactly the original data"}
