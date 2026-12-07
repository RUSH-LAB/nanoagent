"""Writes identifier-validator's skill resource (iban-lengths.csv, the submission's IBAN_LENGTHS) and case 005's
supplier sheet.

    python3 gen.py <repo root>
"""

import csv
import io
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
T = REPO / "tasks/identifier-validator"
sys.path[:0] = [str(T / "verifiers")]
from validate_identifier import IBAN_LENGTHS  # noqa: E402


def write_csv(path, header, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(out.getvalue(), encoding="utf-8")


write_csv(T / "skill/validate-identifier/iban-lengths.csv", ["country", "length"], sorted(IBAN_LENGTHS.items()))
# A bookshop's new-supplier sheet: each publisher's bank IBAN and a sample title's ISBN, as staff typed them.
write_csv(T / "use-cases/files/005/new_suppliers.csv", ["Supplier", "Type", "Identifier"], [
    ("Fjordlys Forlag", "IBAN", "NO93 8601 1117 947"),
    ("Fjordlys Forlag", "ISBN", "978 0 306 40615"),
    ("Éditions du Quai", "IBAN", "FR14 2004 1010 0505 0001 3M02 606"),
    ("Éditions du Quai", "ISBN", "979-10-90636-07-1"),
    ("Brugge Boeken", "IBAN", "BE71-0961-2345-6769"),
    ("Brugge Boeken", "ISBN", "978-3-16-148410-0"),
    ("Kestrel Press", "IBAN", "GB82 WEST 1234 5698 7654 3"),
    ("Kestrel Press", "ISBN", "ISBN 978-1-4028-9462-6"),
])
