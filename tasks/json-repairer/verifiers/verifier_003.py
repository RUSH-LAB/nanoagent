"""Use case 003 of json-repairer: does repaired.json hold exactly the original data as strict JSON?

repaired.json must parse as strict JSON (no NaN or Infinity, no key twice in one object) and equal EXPECTED,
key order and formatting aside, with every value of the same type (1 is not 1.0, "true" is not true).
"""

import json
from pathlib import Path

EXPECTED = '{"type": "FeatureCollection", "features": [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [-95.4018, 29.7174]}, "properties": {"name": "Campus Lake", "elevation_m": -3, "visited": true}}, {"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[-95.4, 29.71], [-95.39, 29.72], [-95.38, 29.725]]}, "properties": {"name": "Loop Trail", "elevation_m": 12.5, "visited": false}}], "bbox": [-95.41, 29.7, -95.37, 29.73]}'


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
