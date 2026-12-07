"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/schema-mapper/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys

sys.path.insert(0, ".")
import generator  # noqa: E402
from contract import Field  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def mapped(n, field_of):
    return [f"{c.header}: {field_of(c).value}" for c in generator.case(V[n].CASE).columns]


MUTANTS = {
    # A decoy (last login, credit limit, sales rep, company, reference or promo code) mapped by its values alone.
    "a decoy mapped by its values": lambda c: generator.LOOKS_LIKE.get(c.kind, c.target),
    # A header naming one field trusted over the values, e.g. a bare "Name" taken as full_name.
    "a vague Name taken as the full name": lambda c: Field.FULL_NAME if c.header in ("Name", "nombre") else c.target,
    # Every column given a field: categories, flags and notes too.
    "nothing left unmapped": lambda c: generator.LOOKS_LIKE.get(c.kind, Field.CUSTOMER_ID) if c.target is Field.UNMAPPED
    else c.target,
}
failed = False
for name, field_of in MUTANTS.items():
    wrong = [n for n in CASES if mapped(n, field_of) != V[n].EXPECTED]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
