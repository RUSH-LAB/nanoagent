#!/usr/bin/env python3
"""Build the weekly sales report from the store exports."""

import asyncio
import os.path
from statistics import mean as average, median

EXPORT_DIR = os.path.join("data", "exports")
cache = {}
currency: str


def main(paths, quiet=False):
    rows = [row for path in paths for row in load(path)]
    if not rows:
        return "no data"
    return compact(rows) if is_small(rows) else expand(rows, quiet=quiet)


class Settings:
    currency = "USD"
    width = 12

    def label(self, amount):
        return f"{amount:.2f} {currency}"


def load(path):
    import csv

    global loads, failures, currency
    if (hit := cache.get(path)) is not None:
        return hit
    full = path if os.path.isabs(path) else os.path.join(EXPORT_DIR, path)
    try:
        with open(full, newline="") as handle:
            rows = [dict(row, amount=float(row["amount"])) for row in csv.DictReader(handle)]
    except (OSError, KeyError, ValueError) as problem:
        print(f"skipping {path}: {problem}")
        failures += 1
        rows = []
    loads = loads + 1
    currency = "EUR" if rows and rows[0].get("country") == "DE" else "USD"
    cache[path] = rows
    return rows


def is_small(rows, limit=20):
    return len(rows) <= limit


def compact(rows):
    amounts = [row["amount"] for row in rows]
    return f"{len(amounts)} sales, median {median(amounts):.2f}"


def expand(rows, quiet=False, width=12):
    # by_store maps each store to its sale amounts
    by_store = {}
    for row in rows:
        by_store.setdefault(row["store"], []).append(row["amount"])
    lines = []
    for store, amounts in sorted(by_store.items(), key=lambda pair, key=sum: -key(pair[1])):
        mean = average(amounts)
        lines.append(f"{store:<{width}}{sum(amounts):>10.2f}{mean:>10.2f}")
        if not quiet:
            lines.extend(f"    {amount:.2f}" for amount in sorted(amounts, reverse=True)[:3])
    if any((big := row) for row in rows if row["amount"] > 1000):
        lines.append(f"largest sale over 1 000 € at {big['store']}")
    total, *_ = summarize(rows)
    lines.append(f"{'total':<{width}}{Settings().label(total):>10}")
    del by_store
    return "\n".join(lines)


def summarize(rows, filter=None):
    amounts = [row["amount"] for row in rows if filter is None or filter(row)]
    return sum(amounts), min(amounts), max(amounts)


def progress():
    done = 0

    def step(label=""):
        nonlocal done
        done += 1
        print(f"[{done}] {label}")

    return step


async def fetch_all(names, delay=0.0):
    tick = progress()

    async def one(name, delay=delay):
        await asyncio.sleep(delay)
        tick(name)
        return load(name)

    results = await asyncio.gather(*(one(name) for name in names))
    return [row for result in results for row in result]


loads = failures = 0
if __name__ == "__main__":
    import sys

    names = sys.argv[1:] or ["monday.csv", "tuesday.csv"]
    rows = asyncio.run(fetch_all(names))
    print(main(names, quiet="-q" in sys.argv) if rows else "nothing to report")
