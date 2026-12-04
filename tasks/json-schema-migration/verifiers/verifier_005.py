"""Use case 005 of json-schema-migration: does users_v2.json hold the right v2 records?

users_v2.json must be a JSON array equal to EXPECTED, records in order, each with exactly the v2 keys and every value
of the same type (1 is not true, "02139" is not 2139).
"""

import json
from pathlib import Path

EXPECTED = [
    {"user_id": 900, "display_name": "Zoë van der Berg", "email": "zoe@example.nl", "enabled": False, "postal_code": "1012 AB", "country_code": "NL"},
    {"user_id": 77, "display_name": "Raj Patel", "email": "raj@example.in", "enabled": True, "postal_code": "000001", "country_code": "IN"},
    {"user_id": 78, "display_name": "Lee", "email": "lee@example.com", "enabled": False, "postal_code": "00000", "country_code": "US"},
]


def check(run):
    path = Path(run) / "workspace" / "users_v2.json"
    if not path.is_file():
        return {"correct": False, "reason": "there is no users_v2.json"}
    try:
        records = json.loads(path.read_text(encoding="utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as error:
        return {"correct": False, "reason": f"users_v2.json is not JSON: {error}"}
    if not isinstance(records, list):
        return {"correct": False, "reason": "users_v2.json is not a JSON array"}
    if len(records) != len(EXPECTED):
        return {"correct": False, "reason": f"users_v2.json has {len(records)} records, not {len(EXPECTED)}"}
    for index, (got, want) in enumerate(zip(records, EXPECTED)):
        if not isinstance(got, dict) or sorted(got) != sorted(want):
            return {"correct": False, "reason": f"record {index + 1} is {got!r}, not an object with the keys {sorted(want)}"}
        for key, value in want.items():
            if type(got[key]) is not type(value) or got[key] != value:
                return {"correct": False, "reason": f"record {index + 1} has {key} {got[key]!r}, not {value!r}"}
    return {"correct": True, "reason": "users_v2.json holds the right records"}
