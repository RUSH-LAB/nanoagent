"""Writes pt-purged-walkforward's files: each case's daily bars, one row per NYSE session (weekdays less the
exchange's holidays) with a seeded random-walk price, as a data vendor's daily CSV.

    python3 gen.py <repo root>
"""

import datetime
import random
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/pt-purged-walkforward/use-cases/files"
HOLIDAYS = {  # NYSE full-day closures
    "2023-01-02", "2023-01-16", "2023-02-20", "2023-04-07", "2023-05-29", "2023-06-19", "2023-07-04", "2023-09-04",
    "2023-11-23", "2023-12-25",
    "2024-01-01", "2024-01-15", "2024-02-19", "2024-03-29", "2024-05-27", "2024-06-19", "2024-07-04", "2024-09-02",
    "2024-11-28", "2024-12-25",
    "2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04",
    "2025-09-01", "2025-11-27", "2025-12-25",
}


def sessions(first, last):
    day, end, out = datetime.date.fromisoformat(first), datetime.date.fromisoformat(last), []
    while day <= end:
        if day.weekday() < 5 and day.isoformat() not in HOLIDAYS:
            out.append(day.isoformat())
        day += datetime.timedelta(days=1)
    return out


# case -> (file name, first day, last day, starting price)
CASES = {
    "001": ("prices.csv", "2024-01-01", "2024-12-31", 182.40),
    "002": ("daily_bars.csv", "2025-01-01", "2025-06-30", 61.25),
    "003": ("q1_2025.csv", "2025-01-01", "2025-03-31", 412.10),
    "004": ("prices.csv", "2023-01-01", "2023-12-31", 94.80),
    "005": ("es_daily.csv", "2023-07-01", "2024-06-30", 4450.00),
}
for case, (name, first, last, price) in CASES.items():
    rng = random.Random(f"walkforward:{case}")
    lines = ["date,open,high,low,close,volume"]
    for day in sessions(first, last):
        opening = price
        price = round(price * (1 + rng.gauss(0.0003, 0.012)), 2)
        high = round(max(opening, price) * (1 + abs(rng.gauss(0, 0.004))), 2)
        low = round(min(opening, price) * (1 - abs(rng.gauss(0, 0.004))), 2)
        lines.append(f"{day},{opening:.2f},{high:.2f},{low:.2f},{price:.2f},{rng.randint(800_000, 4_000_000)}")
    (ROOT / case).mkdir(parents=True, exist_ok=True)
    (ROOT / case / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
