"""Writes pt-technical-signals' price exports, use cases and verifiers, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from logic import solve  # noqa: E402
from signals import FILES, answer, bars  # noqa: E402


def sessions(start, count):
    days, d = [], start
    while len(days) < count:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    return days


def walk(rng, days, price, drift=0.0, vol=0.015, flat_from=None):
    out = []
    for i, d in enumerate(days):
        if flat_from is None or i < flat_from:
            price *= 1 + rng.gauss(drift, vol)
        out.append((d, round(price, 2)))
    return out


def yahoo(case, name, closes, adjust, rng, volume=lambda rng, d: rng.randrange(800000, 5000000)):
    """Close is split-adjusted, as Yahoo gives it; adjust(date) gives the dividend factor of Adj Close. Open/High/Low
    around the close, and all equal to it on a day with no trade or one small one."""
    with (FILES / case / name).open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Date", "Open", "High", "Low", "Close", "Adj Close", "Volume"])
        for d, c in closes:
            traded = volume(rng, d)
            o = round(c * (1 + rng.gauss(0, 0.004)), 2) if traded >= 1000 else c
            high, low = (max(o, c) * 1.006, min(o, c) * 0.994) if traded >= 1000 else (c, c)
            writer.writerow([d.isoformat(), f"{o:.2f}", f"{high:.2f}", f"{low:.2f}", f"{c:.2f}", f"{c * adjust(d):.6f}",
                             traded])


def nasdaq(case, name, closes, rng):
    with (FILES / case / name).open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Date", "Close/Last", "Volume", "Open", "High", "Low"])
        for d, c in reversed(closes):
            o = round(c * (1 + rng.gauss(0, 0.004)), 2)
            writer.writerow([d.strftime("%m/%d/%Y"), f"${c:.2f}", rng.randrange(200000, 900000), f"${o:.2f}",
                             f"${max(o, c) * 1.006:.2f}", f"${min(o, c) * 0.994:.2f}"])


def raw_closes(case, name):
    with (FILES / case / name).open(newline="") as file:
        return sorted((r["Date"], float(r["Close"])) for r in csv.DictReader(file))


def wilder(prices, cutoff, short, long, period):
    values = [c for d, c in prices if d <= cutoff]
    deltas = [b - a for a, b in zip(values, values[1:])]
    gain = sum(max(x, 0) for x in deltas[:period]) / period
    loss = sum(max(-x, 0) for x in deltas[:period]) / period
    for x in deltas[period:]:
        gain = (gain * (period - 1) + max(x, 0)) / period
        loss = (loss * (period - 1) + max(-x, 0)) / period
    rsi = 100 * gain / (gain + loss) if gain + loss else 50.0
    lines = answer(prices, cutoff, short, long, period)
    lines[2] = f"RSI {period}: {rsi:.2f}"
    return lines


def near_tie(prices, cutoff, short, long, period):
    found = solve({"bars": [{"date": d, "close": c} for d, c in prices], "cutoff": cutoff,
                   "short_window": short, "long_window": long, "rsi_period": period})
    return any(abs(v * 100 - round(v * 100)) > 0.49 for v in (found["sma_short"], found["sma_long"], found["rsi"]))


rng = random.Random(7)
CASES = {}
# 001: Yahoo export with a dividend (Adj Close below Close before it), rows after the cutoff
for seed in range(1000):
    r = random.Random(seed)
    days = sessions(date(2024, 10, 1), 140)
    closes = walk(r, days, 187.0, 0.0006)
    yahoo("001", "MRDN.csv", closes, lambda d: 0.9925 if d < date(2025, 2, 14) else 1.0, r)
    p, cutoff = bars("001", "MRDN.csv"), "2025-03-31"
    if not near_tie(p, cutoff, 20, 50, 14) and answer(raw_closes("001", "MRDN.csv"), cutoff, 20, 50, 14)[:2] != answer(p, cutoff, 20, 50, 14)[:2]:
        break
CASES["001"] = ("MRDN.csv", "2025-03-31", 20, 50, 14,
                "I downloaded MRDN's daily history from Yahoo Finance, it's attached. As of the close on March 31, 2025, what"
                " were the 20-day and 50-day simple moving averages, the 14-day RSI, and is it a buy, sell or hold by our"
                " crossover rule?")
# 002: Nasdaq.com export, newest first, $ prices
for seed in range(1000):
    r = random.Random(1000 + seed)
    days = sessions(date(2025, 1, 2), 90)
    closes = walk(r, days, 42.5, -0.002)
    nasdaq("002", "HistoricalData_KLNX.csv", closes, r)
    p = bars("002", "HistoricalData_KLNX.csv")
    if not near_tie(p, "2025-04-25", 10, 30, 14) and answer(p, "2025-04-25", 10, 30, 14)[3] == "Signal: sell":
        break
CASES["002"] = ("HistoricalData_KLNX.csv", "2025-04-25", 10, 30, 14,
                "Here's the price history I exported from nasdaq.com for KLNX. Using closes"
                " through Friday April 25, 2025, give me the 10-day and 30-day SMAs, the 14-day RSI and the signal.")
# 004: Yahoo export across a 2-for-1 split on June 16 (Yahoo already adjusts Close and Adj Close for it) and a
# dividend on June 2
SPLIT = "2025-06-16"
for seed in range(1000):
    r = random.Random(2000 + seed)
    days = sessions(date(2025, 4, 1), 100)
    closes = walk(r, days, 61.0, 0.001)
    yahoo("004", "VRTA.csv", closes, lambda d: 0.9962 if d < date(2025, 6, 2) else 1.0, r)
    p = bars("004", "VRTA.csv")
    if not near_tie(p, "2025-07-03", 5, 20, 14):
        break
CASES["004"] = ("VRTA.csv", "2025-07-03", 5, 20, 14,
                "VRTA did a 2-for-1 split in June. With the attached Yahoo download, what are the 5-day and 20-day SMAs"
                " and the 14-day RSI as of July 3, 2025, and the signal?")
# 005: a thinly traded stock: a few thousand shares a day, then weeks with no trade or one small trade at the
# same price, so the close does not move
r = random.Random(3000)
days = sessions(date(2025, 8, 1), 60)
closes = walk(r, days, 8.4, 0.0, 0.01, flat_from=38)
flat = days[38]
yahoo("005", "PNWD.csv", closes, lambda d: 1.0, r,
      lambda rng, d: rng.randrange(1500, 24000) if d < flat else rng.choice([0, 0, 0, 100, 200, 500]))
CASES["005"] = ("PNWD.csv", "2025-10-23", 10, 20, 14,
                "PNWD barely trades, so I'm curious what the indicators say. Using the attached Yahoo download, what were the"
                " 10-day and 20-day SMAs, the 14-day RSI and the signal as of October 23, 2025?")
THREE = [("2026-01-05", 100.0), ("2026-01-06", 102.0), ("2026-01-07", 99.0), ("2026-01-08", 101.0),
         ("2026-01-09", 104.0), ("2026-01-12", 103.0), ("2026-01-13", 107.0), ("2026-01-14", 50.0)]

inputs = {}
for case, (name, cutoff, short, long, period, prompt) in sorted(CASES.items()):
    inputs[case] = (bars(case, name), cutoff, short, long, period)
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}},
        indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of pt-technical-signals: {name} as of {cutoff}."""\n\n'
        "from signals import answer, bars, check_answer\n\n"
        f"# The date and windows the prompt asks for.\n"
        f'EXPECTED = answer(bars("{case}", "{name}"), "{cutoff}", {short}, {long}, {period})\n\n\n'
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
inputs["003"] = (THREE, "2026-01-13", 2, 4, 3)
(task / "use-cases/003.json").write_text(json.dumps({
    "prompt": "Small example to check my spreadsheet. Closes: 100 on Jan 5 2026, 102 on Jan 6, 99 on Jan 7, 101 on Jan 8,"
              " 104 on Jan 9, 103 on Jan 12, 107 on Jan 13 and 50 on Jan 14 (that last one is a bad tick, it came in"
              " after the cutoff anyway). As of Jan 13, what are the 2-day and 4-day SMAs, the 3-day RSI and the signal?",
    "verifier": "verifiers/verifier_003.py"}, indent=2) + "\n")
(task / "verifiers/verifier_003.py").write_text(
    '"""Use case 003 of pt-technical-signals: eight closes told in the prompt, as of 2026-01-13."""\n\n'
    "from signals import answer, check_answer\n\n"
    f"# The closes the prompt tells.\nPRICES = {THREE!r}\n"
    'EXPECTED = answer(PRICES, "2026-01-13", 2, 4, 3)\n\n\n'
    "def check(run):\n    return check_answer(run, EXPECTED)\n")
for case in sorted(inputs):
    print(case, answer(*inputs[case]))
    assert not near_tie(*inputs[case]), case


def changes(label, mistake):
    found = [case for case, args in inputs.items() if mistake(case, *args) != answer(*args)]
    assert found, label
    print(f"{label}: changes cases {found}")


changes("Close instead of Adj Close", lambda c, p, *a: answer(raw_closes(c, CASES[c][0]), *a) if c in ("001", "004", "005") else answer(p, *a))
changes("split adjusted again", lambda c, p, *a: answer([(d, x / 2 if c == "004" and d < SPLIT else x) for d, x in p], *a))
changes("bars after the cutoff used", lambda c, p, cut, *a: answer(p, max(d for d, _ in p), *a))
changes("cutoff day left out", lambda c, p, cut, *a: answer(p, max(d for d, _ in p if d < cut), *a))
changes("Wilder's smoothed RSI", lambda c, *a: wilder(*a))
changes("RSI over period closes, not period changes", lambda c, p, cut, s, lg, n: answer(p, cut, s, lg, n - 1)[:2] + [
    answer(p, cut, s, lg, n - 1)[2].replace(f"RSI {n - 1}", f"RSI {n}")] + answer(p, cut, s, lg, n - 1)[3:])
changes("flat RSI given as 0", lambda c, *a: [x.replace(": 50.00", ": 0.00") if x.startswith("RSI") else x for x in answer(*a)])
changes("signal from the two averages alone", lambda c, *a: answer(*a)[:3] + [
    "Signal: " + ("buy" if float(answer(*a)[0].split(": ")[1]) > float(answer(*a)[1].split(": ")[1]) else "sell")])
