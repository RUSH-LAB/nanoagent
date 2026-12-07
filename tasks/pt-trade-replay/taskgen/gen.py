"""Writes each pt-trade-replay case's trades.csv from the student's fixed logs (src/plugin/data.py), rows in the
log's own (not date) order. Run from the repo root."""

import csv
import sys
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "submissions/pt-trade-replay/src/plugin"))
from data import CASES  # noqa: E402

# Case 002's purchase made affordable but for its fee (990 + 15 against 1000 cash), so the fee decides it.
CASES["all-rejected"]["trades"][1] = {**CASES["all-rejected"]["trades"][1], "qty": 99, "fee": 15.0}
NUMBER = {"main": "001", "all-rejected": "002", "same-day": "003", "bad-rows": "004", "duplicate-ids": "005"}
for name, case in CASES.items():
    folder = ROOT / "tasks/pt-trade-replay/use-cases/files" / NUMBER[name]
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "trades.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["id", "date", "ticker", "side", "qty", "price", "fee"])
        for t in case["trades"]:
            writer.writerow([t["id"], t["date"], t["ticker"], t["side"], t["qty"], f"{t['price']:.2f}", f"{t['fee']:.2f}"])
    print(NUMBER[name], name, case["initial_cash"], case["final_prices"])
