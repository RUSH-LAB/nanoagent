"""Writes schema-mapper's files: each case's customer export as a CSV (the submission's export for the case number,
its 10 columns' headers over 24 customers made by rows.py), and the verifier's copies of the submission's
generator and vocabulary.

    uv run python gen.py <repo root>            writes the files
    uv run python gen.py <repo root> <n>...     prints those case numbers' columns
"""

import csv
import io
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
T = REPO / "tasks/schema-mapper"
SUBMISSION = REPO / "submissions/schema-mapper"
sys.path[:0] = [str(SUBMISSION / "src"), str(SUBMISSION)]
from plugin import generator  # noqa: E402

CASES = {"001": (42, "customers_export.csv"), "002": (117, "crm_dump.csv"), "003": (305, "kunden.csv"),
         "004": (588, "export_2025.csv"), "005": (903, "clientes.csv")}

if sys.argv[2:]:
    for number in map(int, sys.argv[2:]):
        for column in generator.case(number).columns:
            print(number, repr(column.header), column.kind, column.target.value, column.samples)
        print()
    raise SystemExit

# The submission's samples were drawn column by column (a row's last name and full name were different people), so the
# rows are made here, one customer each, in the style of each column's samples (rows.py).
sys.modules["generator"] = generator
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rows import rows  # noqa: E402

for case, (number, name) in CASES.items():
    columns = generator.case(number).columns
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\r\n")
    writer.writerow([column.header for column in columns])
    for row in rows(number, 24):
        writer.writerow(row)
    (T / f"use-cases/files/{case}").mkdir(parents=True, exist_ok=True)
    (T / f"use-cases/files/{case}/{name}").write_text(out.getvalue(), encoding="utf-8")

(T / "verifiers").mkdir(parents=True, exist_ok=True)
(T / "verifiers/generator.py").write_text((SUBMISSION / "src/plugin/generator.py").read_text()
                                          .replace("from plugin import vocab", "import vocab"))
(T / "verifiers/vocab.py").write_text((SUBMISSION / "src/plugin/vocab.py").read_text())
