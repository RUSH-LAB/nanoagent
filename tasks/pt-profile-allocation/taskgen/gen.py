"""Build pt-profile-allocation: the student's rules.py (is_valid, best) copied into verifiers/, and per case the
model's weekly screen as the trader exports it (screen.csv: ticker, company, sector, score) with the risk limits told
in the message. The student's universe is case 001. Checks every plausible shortcut misses the optimum in some case.
Run from the worktree: <repo>/.venv/bin/python gen.py"""

import csv
import importlib
import io
import json
import shutil
import sys
from pathlib import Path

TASK = "pt-profile-allocation"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "src/plugin/rules.py", OUT / "verifiers/rules.py")
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.data import UNIVERSE  # noqa: E402

REAL = {"AAA": ("CRWD", "CrowdStrike"), "BBB": ("NOW", "ServiceNow"), "CCC": ("AMAT", "Applied Materials"),
        "DDD": ("ISRG", "Intuitive Surgical"), "EEE": ("VRTX", "Vertex Pharmaceuticals"), "FFF": ("COP", "ConocoPhillips"),
        "GGG": ("OXY", "Occidental Petroleum"), "HHH": ("C", "Citigroup"), "III": ("GS", "Goldman Sachs"),
        "JJJ": ("DUK", "Duke Energy")}
SCREENS = {
    # The student's universe (sectors and scores) under real tickers: placeholder tickers are no trader's screen.
    "001": [(REAL[t][0], REAL[t][1], {"Tech": "Technology", "Health": "Health Care", "Finance": "Financials"}.get(s, s), c)
            for t, s, c in UNIVERSE],
    "002": [("NVDA", "NVIDIA", "Technology", 0.88), ("MSFT", "Microsoft", "Technology", 0.84),
            ("AVGO", "Broadcom", "Technology", 0.71), ("LLY", "Eli Lilly", "Health Care", 0.79),
            ("UNH", "UnitedHealth Group", "Health Care", 0.12), ("JPM", "JPMorgan Chase", "Financials", 0.64),
            ("V", "Visa", "Financials", 0.58), ("XOM", "Exxon Mobil", "Energy", -0.31),
            ("COST", "Costco", "Consumer Staples", 0.47), ("PG", "Procter & Gamble", "Consumer Staples", 0.09),
            ("CAT", "Caterpillar", "Industrials", 0.52), ("NEE", "NextEra Energy", "Utilities", -0.04)],
    "003": [("AMD", "Advanced Micro Devices", "Technology", 0.73), ("CRM", "Salesforce", "Technology", 0.69),
            ("ORCL", "Oracle", "Technology", 0.66), ("ADBE", "Adobe", "Technology", 0.61),
            ("ABBV", "AbbVie", "Health Care", 0.44), ("MRK", "Merck", "Health Care", 0.42),
            ("GS", "Goldman Sachs", "Financials", 0.38), ("HD", "Home Depot", "Consumer Discretionary", 0.21),
            ("KO", "Coca-Cola", "Consumer Staples", 0.06)],
    "004": [("TSLA", "Tesla", "Consumer Discretionary", -0.42), ("NKE", "Nike", "Consumer Discretionary", -0.18),
            ("INTC", "Intel", "Technology", -0.55), ("PFE", "Pfizer", "Health Care", 0.07),
            ("BA", "Boeing", "Industrials", -0.27), ("DIS", "Walt Disney", "Communication Services", -0.11),
            ("WMT", "Walmart", "Consumer Staples", 0.15), ("CVX", "Chevron", "Energy", -0.09),
            ("T", "AT&T", "Communication Services", -0.02), ("MMM", "3M", "Industrials", -0.36)],
    "005": [("ASML", "ASML Holding", "Technology", 0.91), ("TSM", "Taiwan Semiconductor", "Technology", 0.87),
            ("SAP", "SAP", "Technology", 0.83), ("NVO", "Novo Nordisk", "Health Care", 0.77),
            ("AZN", "AstraZeneca", "Health Care", 0.74), ("SHEL", "Shell", "Energy", 0.35),
            ("TTE", "TotalEnergies", "Energy", 0.33), ("HSBC", "HSBC Holdings", "Financials", 0.29),
            ("UL", "Unilever", "Consumer Staples", 0.26), ("SONY", "Sony Group", "Consumer Discretionary", 0.18),
            ("TM", "Toyota Motor", "Consumer Discretionary", 0.16)],
}
# (position cap, sector cap, cash floor) in percent, and the message.
CASES = {
    "001": ((20, 40, 10), "Here's this week's screen from my scoring model, attached. Can you build my allocation for the moderate profile? That's no single stock above 20 percent, no sector above 40 percent, and at least 10 percent left in cash. I want the highest total score the limits allow."),
    "002": ((10, 30, 20), "Attached is the latest model screen. I'm keeping the conservative limits this quarter: at most 10 percent in any one name, at most 30 percent in any sector, and a 20 percent cash floor. What weights give the best total score?"),
    "003": ((35, 60, 0), "New screen attached. I'm running the aggressive profile on this account, so up to 35 percent in a single stock, up to 60 percent in one sector, and no cash floor at all. Please work out the allocation with the highest total score."),
    "004": ((20, 40, 10), "Rough week for the model, see the attached screen. Same moderate limits as always: 20 percent max per stock, 40 percent max per sector, at least 10 percent cash. What should I hold to get the best total score?"),
    "005": ((15, 25, 5), "Here's the screen for the international sleeve. Limits for this one are 15 percent per stock, 25 percent per sector and at least 5 percent cash. Can you give me the weights with the highest total score?"),
}
VERIFIER = '''"""Use case {n} of pt-profile-allocation: the screen in use-cases/files/{n}/screen.csv under the message's limits."""

from allocation import check_allocation, expected_lines, read_case

CASE = read_case("{n}", position={p}, sector={s}, cash={c})
EXPECTED = expected_lines(CASE)


def check(run):
    return check_allocation(run, CASE)
'''
for n, rows in SCREENS.items():
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["Ticker", "Company", "Sector", "Score"])
    writer.writerows([t, name, sector, f"{score:.2f}"] for t, name, sector, score in rows)
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "screen.csv").write_text(out.getvalue(), encoding="utf-8")
    (p, s, c), prompt = CASES[n]
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, p=p, s=s, c=c), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {"screen.csv": f"use-cases/files/{n}/screen.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

sys.path.insert(0, str(OUT / "verifiers"))
allocation = importlib.import_module("allocation")
cases = {n: allocation.read_case(n, *CASES[n][0]) for n in CASES}
for n, case in cases.items():
    print(n, allocation.expected_lines(case))


def fill(case, order, sector_cap=True, cash_floor=True, negatives=False, stop_short=False):
    """A greedy fill in ``order``; the variants are the shortcuts."""
    budget = 100 - (case["min_cash"] * 100 if cash_floor else 0)
    room, weights = {}, {}
    for row in order:
        if budget <= 0 or (row["score"] <= 0 and not negatives):
            break
        left = room.setdefault(row["sector"], case["max_sector"] * 100 if sector_cap else 100)
        weight = max(0, min(case["max_position"] * 100, left, budget))
        if stop_short and weight < case["max_position"] * 100:
            break
        if weight:
            weights[row["ticker"]] = weight
            room[row["sector"]] = left - weight
            budget -= weight
    return weights


def by_score(case):
    return sorted(case["universe"], key=lambda r: -r["score"])


SHORTCUTS = {
    "the sector cap ignored": lambda case: fill(case, by_score(case), sector_cap=False),
    "the cash floor ignored": lambda case: fill(case, by_score(case), cash_floor=False),
    "the listed order, not the scores": lambda case: fill(case, case["universe"]),
    "stopping at the first stock short of the cap": lambda case: fill(case, by_score(case), stop_short=True),
    "negative scores held to fill the budget": lambda case: fill(case, by_score(case), negatives=True),
    "equal weights over the positive scores": lambda case: {r["ticker"]: (100 - case["min_cash"] * 100) / len(pos)
                                                            for pos in [[r for r in case["universe"] if r["score"] > 0]] for r in pos},
}
for name, shortcut in SHORTCUTS.items():
    hits = [n for n, case in cases.items() if allocation.verdict(case, shortcut(case), None, name)["correct"] is False]
    print(f"{name:46} caught by {', '.join(hits) or 'NONE'}")
    assert hits, name
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
