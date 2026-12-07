"""Turn gen2.py's files into what the person really has (run once, on the old forms):
constituents.json -> nasdaq100_<date saved>.csv as Nasdaq's site exports it (Symbol,Company Name);
trades.csv + trade_corrections.csv -> one tick file, trades.csv, with each cancel or correction in the stream at the
time it was reported, naming the trade it fixes (time,symbol,type,price,orig_time,orig_price)."""

import csv
import json
import sys
from pathlib import Path

FILES = Path(sys.argv[1])  # tasks/nasdaq100-weekly-drop/use-cases/files

for folder in sorted(FILES.iterdir()):
    snapshot = json.loads((folder / "constituents.json").read_text())
    day, clock = snapshot["as_of"].split()
    assert clock == "20:00"
    with (folder / f"nasdaq100_{day}.csv").open("w", newline="") as file:
        out = csv.writer(file)
        out.writerow(["Symbol", "Company Name"])
        out.writerows([m["symbol"], m["company"]] for m in snapshot["members"])
    with (folder / "trades.csv").open(newline="") as file:
        rows = [(r["time"], r["symbol"], "trade", r["price"], "", "") for r in csv.DictReader(file)]
    trades = set(rows)
    with (folder / "trade_corrections.csv").open(newline="") as file:
        for r in csv.DictReader(file):
            assert (r["trade_time"], r["symbol"], "trade", r["trade_price"], "", "") in trades
            kind = {"cancel": "cancel", "correct": "correction"}[r["action"]]
            rows.append((r["reported"] + ":00", r["symbol"], kind, r["corrected_price"], r["trade_time"], r["trade_price"]))
    rows.sort(key=lambda r: (r[0], r[2] != "trade", r[1]))
    with (folder / "trades.csv").open("w", newline="") as file:
        out = csv.writer(file)
        out.writerow(["time", "symbol", "type", "price", "orig_time", "orig_price"])
        out.writerows(rows)
    (folder / "constituents.json").unlink()
    (folder / "trade_corrections.csv").unlink()
    print(folder.name, day, len(rows))
