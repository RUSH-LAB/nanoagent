"""The student's migration (src/plugin/logic.py: _convert, with contract.py's LegacyUser and UserV2 as plain
dataclasses), the case's legacy export read in its own format, and the check of the users_v2.json the agent leaves."""

import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


@dataclass
class LegacyUser:
    id: int
    full_name: str
    email: str
    active: str
    zip: str
    country: str


@dataclass
class UserV2:
    user_id: int
    display_name: str
    email: str
    enabled: bool
    postal_code: str
    country_code: str


def _convert(user):
    return UserV2(user.id, ' '.join(user.full_name.split()), user.email.strip().lower(),
                  user.active.strip().lower() in ('yes', 'true', '1'), user.zip.strip(),
                  user.country.strip().upper() or 'US')


def read_legacy(path):
    """The records of a legacy export: a CSV with a header row, a JSON array, or JSON Lines; every value as
    written, the id as a whole number."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".csv":
        rows = list(csv.DictReader(text.splitlines()))
    elif path.suffix == ".jsonl":
        rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    else:
        rows = json.loads(text)
    return [LegacyUser(int(row["id"]), row["full_name"], row["email"], row["active"], row["zip"], row["country"])
            for row in rows]


def expected(case, name):
    """{"users_v2.json": its text}: one v2 record per legacy record, in order."""
    records = [asdict(_convert(user)) for user in read_legacy(CASES / case / name)]
    return {"users_v2.json": json.dumps(records, indent=2, ensure_ascii=False) + "\n"}


def check_file(run, expected_files):
    """users_v2.json must parse as JSON and equal EXPECTED's records exactly: order, keys, values and types."""
    path = Path(run) / "workspace/users_v2.json"
    if not path.is_file():
        return {"correct": False, "reason": "users_v2.json is missing from the working folder"}
    try:
        got = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as error:
        return {"correct": False, "reason": f"users_v2.json is not valid JSON: {error}"}
    want = json.loads(expected_files["users_v2.json"])
    if not isinstance(got, list) or len(got) != len(want):
        return {"correct": False, "reason": f"users_v2.json holds {len(got) if isinstance(got, list) else type(got).__name__} records, expected {len(want)}"}
    for index, (record, right) in enumerate(zip(got, want), start=1):
        if not isinstance(record, dict) or sorted(record) != sorted(right):
            return {"correct": False, "reason": f"record {index} is {record!r}, expected the keys {sorted(right)}"}
        for key, value in right.items():
            if record[key] != value or type(record[key]) is not type(value):
                shown = json.dumps(record, indent=2, ensure_ascii=False)
                return {"correct": False, "reason": f"record {index} {key} is wrong, expected {value!r}; the record:\n{shown}"}
    return {"correct": True, "reason": "every record matches"}
