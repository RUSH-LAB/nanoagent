"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/identifier-validator/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys
from unittest import mock

sys.path.insert(0, ".")
import validate_identifier as v  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {n: importlib.import_module(f"verifier_{n}").EXPECTED for n in CASES}
ORIGINAL_IBAN, ORIGINAL_ISBN = v._validate_iban, v._validate_isbn13


def run(n):
    return importlib.reload(importlib.import_module(f"verifier_{n}")).EXPECTED


def no_check_once_failed(value, original):
    result = original(value)
    if not result.valid:
        result.computed_check = None
    return result


MUTANTS = {
    "hyphens stripped from an IBAN": ("_validate_iban", lambda value: ORIGINAL_IBAN(value.replace("-", ""))),
    "words such as ISBN stripped": ("_validate_isbn13", lambda value: ORIGINAL_ISBN(value.replace("ISBN", ""))),
    "no IBAN check digits once it fails": ("_validate_iban", lambda value: no_check_once_failed(value, ORIGINAL_IBAN)),
    "no ISBN check digit once it fails": ("_validate_isbn13", lambda value: no_check_once_failed(value, ORIGINAL_ISBN)),
    "any 13-digit prefix accepted": ("_ISBN_PREFIXES", ("978", "979", "977")),
    "check digit before prefix": ("_validate_isbn13", lambda value: (
        lambda r: (setattr(r, "reason", "check-digit-mismatch") if r.reason == "bad-format"
                   and r.isbn_check_digit != r.computed_check else None, r)[1])(ORIGINAL_ISBN(value))),
}
failed = False
for name, (target, new) in MUTANTS.items():
    with mock.patch.object(v, target, new):
        wrong = [n for n in CASES if run(n) != RIGHT[n]]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
