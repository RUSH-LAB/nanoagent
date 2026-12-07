"""Case 002: TER, added after Friday 2026-11-27's early close, gaps down on that Friday, so reading "after the close of
trading on" as "prior to market open on" measures it from Wednesday's close and lists it (after_close_as_open)."""

import csv
import sys
from decimal import Decimal
from pathlib import Path

TAPE = Path(sys.argv[1]) / "use-cases/files/002/trades.csv"  # sys.argv[1]: tasks/nasdaq100-weekly-drop
with TAPE.open(newline="") as file:
    rows = list(csv.DictReader(file))
for row in rows:
    if row["symbol"] == "TER" and row["time"].startswith("2026-11-27") and row["type"] == "trade":
        assert not row["orig_time"]
        row["price"] = str((Decimal(row["price"]) * Decimal("0.937")).quantize(Decimal("0.01")))
with TAPE.open("w", newline="") as file:
    out = csv.DictWriter(file, fieldnames=list(rows[0]))
    out.writeheader()
    out.writerows(rows)
