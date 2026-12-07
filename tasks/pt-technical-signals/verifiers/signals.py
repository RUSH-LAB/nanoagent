"""A case's answer lines, computed by the student's logic.solve from the case's price history, and the check of a
run's answer.

Two export forms are read: Yahoo Finance's (Date YYYY-MM-DD, Open, High, Low, Close, Adj Close, Volume; the price is
Adj Close) and Nasdaq.com's (Date MM/DD/YYYY, Close/Last as $12.34, Volume, Open, High, Low, newest first; the price
is Close/Last).
"""

import csv
import json
import re
from datetime import datetime
from pathlib import Path

from logic import solve

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def bars(case, name):
    """The export's daily (date, price), oldest first."""
    with (FILES / case / name).open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    if "Adj Close" in rows[0]:
        found = [(r["Date"], float(r["Adj Close"])) for r in rows]
    else:
        found = [(datetime.strptime(r["Date"], "%m/%d/%Y").date().isoformat(), float(r["Close/Last"].lstrip("$")))
                 for r in rows]
    return sorted(found)


def number(value):
    return f"{value:.2f}"


def answer(prices, cutoff, short, long, period):
    """`SMA <short>: x`, `SMA <long>: y`, `RSI <period>: z` (2 decimals) and `Signal: buy|sell|hold`."""
    found = solve({"bars": [{"date": d, "close": c} for d, c in prices], "cutoff": cutoff,
                   "short_window": short, "long_window": long, "rsi_period": period})
    return [f"SMA {short}: {number(found['sma_short'])}", f"SMA {long}: {number(found['sma_long'])}",
            f"RSI {period}: {number(found['rsi'])}", f"Signal: {found['signal']}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    got = [re.sub(r"\s+", " ", re.sub(r"\s*:\s*", ": ", line)) for line in got]
    for line, want in zip(got, expected):
        if line.lower() != want.lower():
            return {"correct": False, "reason": f"got {line!r}, expected {want!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, expected {len(expected)}"}
    return {"correct": True, "reason": "the averages, RSI and signal are right"}
