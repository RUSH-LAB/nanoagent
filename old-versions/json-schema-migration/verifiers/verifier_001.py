"""Use case 001 of json-schema-migration: does users_v2.json hold the right v2 records?

users_v2.json must be a JSON array equal to EXPECTED, records in order, each with exactly the v2 keys and every value
of the same type (1 is not true, "02139" is not 2139).
"""

import json
from pathlib import Path

EXPECTED = [
    {"user_id": 2001, "display_name": "Priya Raman", "email": "priya.raman@example.com", "enabled": True, "postal_code": "02139", "country_code": "US"},
    {"user_id": 2002, "display_name": "Tomás Ortega", "email": "tomas@example.es", "enabled": False, "postal_code": "28013", "country_code": "ES"},
    {"user_id": 2003, "display_name": "Wen Li", "email": "wen.li@example.com", "enabled": True, "postal_code": "00601", "country_code": "US"},
    {"user_id": 2004, "display_name": "Joe Black", "email": "joe@example.com", "enabled": False, "postal_code": "60614", "country_code": "US"},
    {"user_id": 2005, "display_name": "Hana Sato", "email": "hana@example.jp", "enabled": True, "postal_code": "100-0001", "country_code": "JP"},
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
