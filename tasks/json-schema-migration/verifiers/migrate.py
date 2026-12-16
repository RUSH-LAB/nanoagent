"""The student's migration (src/plugin/logic.py: _convert, with contract.py's LegacyUser and UserV2 as plain
dataclasses), the case's legacy export read in its own format and shape, and the check of the users_v2.json the agent
leaves."""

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
    zip: str | int
    country: str


@dataclass
class UserV2:
    user_id: int
    display_name: str
    email: str
    enabled: bool
    postal_code: str
    country_code: str


def _postal_code(value, country_code):
    """A zip given as text only loses the whitespace around it; a US one given as a number gets its leading zeros back."""
    if isinstance(value, str):
        return value.strip()
    if type(value) is not int or not 0 <= value <= 99999 or country_code != 'US':
        raise ValueError(f"the zip {value!r} in {country_code} is neither text nor a US ZIP code")
    return f"{value:05d}"


def _convert(user):
    country_code = user.country.strip().upper() or 'US'
    return UserV2(user.id, ' '.join(user.full_name.split()), user.email.strip().lower(),
                  user.active.strip().lower() in ('yes', 'true', '1'), _postal_code(user.zip, country_code), country_code)


def _rows(path):
    """The rows of a file, every value as written: a CSV with a header row, a JSON array, or JSON Lines."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".csv":
        return list(csv.DictReader(text.splitlines()))
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    return json.loads(text)


def _whole(value):
    """An id as the exact whole number it is, from a JSON number or from text with or without leading zeros."""
    if type(value) not in (int, str):
        raise ValueError(f"the id {value!r} is not a whole number")
    return int(value)


def _blank(value):
    """A missing or null value as blank text, for the exports whose rules say so."""
    return "" if value is None else value


def _legacy(row):
    return LegacyUser(_whole(row["id"]), row["full_name"], row["email"], row["active"], row["zip"], row["country"])


def read_legacy(path):
    """An export of plain legacy records."""
    return [_legacy(row) for row in _rows(path)]


def read_versions(path):
    """An export of version 1 records, which are plain, and version 2 records, read only from version 2's own fields."""
    users = []
    for row in _rows(path):
        if row["version"] == 1:
            users.append(_legacy(row))
        elif row["version"] == 2:
            contact = row["contact"]
            users.append(LegacyUser(_whole(row["id"]), f"{row['first_name']} {row['last_name']}", contact["email"],
                                    row["active"], contact["zip"], contact["country"]))
        else:
            raise ValueError(f"no record has the version {row['version']!r}")
    return users


def read_linked(accounts, profiles, addresses):
    """One user per account, with its profile and its primary address, or else the first of its addresses."""
    profiles, addresses, users = _rows(profiles), _rows(addresses), []
    for account in _rows(accounts):
        number = _whole(account["id"])
        own = [row for row in profiles if _whole(row["account_id"]) == number]
        places = [row for row in addresses if _whole(row["account_id"]) == number]
        primary = [row for row in places if row["primary"]]
        if len(own) > 1 or len(primary) > 1:
            raise ValueError(f"account {number} has {len(own)} profiles and {len(primary)} primary addresses")
        profile, address = (own or [{}])[0], (primary or places or [{}])[0]
        users.append(LegacyUser(number, _blank(profile.get("full_name")), _blank(profile.get("email")), account["active"],
                                _blank(address.get("zip")), _blank(address.get("country"))))
    return users


def read_edited(export, edits):
    """An export of plain records with each edit written over its one user's record in turn; a null clears the field."""
    rows = _rows(export)
    for edit in _rows(edits):
        [row] = [row for row in rows if _whole(row["id"]) == _whole(edit["id"])]
        row.update(edit)
    return [_legacy({field: _blank(value) for field, value in row.items()}) for row in rows]


def read_employers(path):
    """The members of each employer, the zip and the country each from the employer where the member's own is blank."""
    users = []
    for employer in _rows(path):
        for member in employer["members"]:
            own = {field: _blank(member.get(field)) for field in ("zip", "country")}
            users.append(_legacy(member | {field: value if value.strip() else _blank(employer.get(field)) for field, value in own.items()}))
    return users


def expected(case, *names, read=read_legacy):
    """{"users_v2.json": its text}: one v2 record per user ``read`` finds in the case's files, in order."""
    records = [asdict(_convert(user)) for user in read(*(CASES / case / name for name in names))]
    return {"users_v2.json": json.dumps(records, indent=2, ensure_ascii=False) + "\n"}


def _keys_once(pairs):
    """A JSON object, rejected when a key is written twice, where json.loads alone would keep the last value."""
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError(f"an object has a key twice: {[key for key, _ in pairs]}")
    return record


def check_file(run, expected_files):
    """users_v2.json must parse as JSON and equal EXPECTED's records exactly: order, keys, values and types."""
    path = Path(run) / "workspace/users_v2.json"
    if not path.is_file():
        return {"correct": False, "reason": "users_v2.json is missing from the working folder"}
    try:
        got = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_keys_once)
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
