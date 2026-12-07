"""Checks that no json-schema-migration case is degenerate: each plausible mistake, another conversion, changes at
least one case's file. Run from tasks/json-schema-migration/verifiers."""

import importlib
import json
import sys
from dataclasses import asdict

sys.path.insert(0, ".")
import migrate  # noqa: E402

NAMES = {"001": "legacy_users.csv", "002": "export.json", "003": "users_export.json", "004": "signups.jsonl",
         "005": "customers_legacy.csv"}
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in NAMES}
right = migrate._convert


def variant(**fields):
    def convert(user):
        record = asdict(right(user))
        for key, make in fields.items():
            record[key] = make(user)
        return migrate.UserV2(**record)
    return convert


def records(case, convert, order=None):
    out = [asdict(convert(user)) for user in migrate.read_legacy(migrate.CASES / case / NAMES[case])]
    return sorted(out, key=order) if order else out


def mistake(name, convert=right, order=None):
    changed = [case for case in NAMES if records(case, convert, order) != json.loads(MODULES[case].EXPECTED["users_v2.json"])]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert all(records(case, right) == json.loads(MODULES[case].EXPECTED["users_v2.json"]) for case in NAMES)
results = [
    mistake("the postal code as a number", variant(postal_code=lambda u: str(int(u.zip.strip().replace(" ", "") or 0)) if u.zip.strip().isdigit() else u.zip.strip())),
    mistake("any other active value read as yes", variant(enabled=lambda u: u.active.strip().lower() not in ("no", "false", "0"))),
    mistake("a blank country left blank", variant(country_code=lambda u: u.country.strip().upper())),
    mistake("only the ends of the name trimmed", variant(display_name=lambda u: u.full_name.strip())),
    mistake("only spaces collapsed, not tabs", variant(display_name=lambda u: " ".join(part for part in u.full_name.strip().split(" ") if part))),
    mistake("the email not lower-cased", variant(email=lambda u: u.email.strip())),
    mistake("the records sorted by id", order=lambda r: r["user_id"]),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
