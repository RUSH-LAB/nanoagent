"""Writes tasks/wash-sale-lot-auditor: python3 gen.py <repo>. Each case is one year of trades from the student's
seeded generator (src/plugin/trades.py, build_case), saved as the brokerage's trade history export
(trade_history.csv, day N of 2026 as its date, the student's made-up tickers as real symbols). The verifier
recomputes the audit with wash.py; this script checks it against the student's answer and that each plausible
mistake changes some case's answer."""

import csv
import json
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
STUDENT = REPO / "submissions/wash-sale-lot-auditor"
OUT = REPO / "tasks/wash-sale-lot-auditor"
HERE = Path(__file__).resolve().parent
SYMBOL = {"ACME": "CSCO", "BOLT": "KO", "CRUX": "NKE", "DUNE": "VZ", "ECHO": "MDT", "FERN": "GILD"}

CASES = {
    "001": {"seed": 17, "prompt": "Doing my 2026 taxes and my broker's 1099 doesn't look right to me. Attached is my "
                                  "trade history export for the year. Can you work out each sale's realized gain or "
                                  "loss after wash sales, how much loss was disallowed, and my total?"},
    "002": {"seed": 4, "prompt": "I sold a couple of positions at a loss this year and then bought back in, so I "
                                 "think some of it got caught by the wash sale rule. Here's my brokerage history, "
                                 "attached. What's the realized gain and disallowed loss on each sale, and the total?"},
    "003": {"seed": 58, "prompt": "My accountant asked me for a wash sale breakdown of this year's trades. The "
                                  "export from my brokerage account is attached. Please give me each sale's realized "
                                  "result and disallowed loss, plus the year's total realized."},
    "004": {"seed": 233, "prompt": "Can you check my trades for wash sales? Attached is everything I did in my taxable "
                                   "account in 2026. For each sale I need the realized gain or loss after "
                                   "adjustments and the disallowed amount, then the total."},
    "005": {"seed": 901, "prompt": "Trying to figure out how much of my losses I can actually claim for 2026. My "
                                   "trade history is attached. Work through the wash sales and give me each sale's "
                                   "realized and disallowed amounts and the total realized."},
}

VERIFIER = '''"""Verifier for wash-sale-lot-auditor case {n}: the student's trades for seed {seed} (wash.py)."""

from wash import answer, check_answer

EXPECTED = answer("{n}")


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.copy(HERE / "wash.py", OUT / "verifiers/wash.py")
sys.path[:0] = [str(OUT / "verifiers"), str(STUDENT), str(STUDENT / "src")]
import wash  # noqa: E402
from plugin.trades import build_case  # noqa: E402


def written(day):
    return (date(2026, 1, 1) + timedelta(days=day - 1)).strftime("%m/%d/%Y")


for n, spec in CASES.items():
    case = build_case(spec["seed"])
    folder = OUT / "use-cases/files" / n
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    with open(folder / "trade_history.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Trade Date", "Action", "Symbol", "Quantity", "Price"])
        for trade in case.trades:
            writer.writerow([written(trade.day), "Bought" if trade.side.value == "buy" else "Sold", SYMBOL[trade.ticker],
                             trade.shares, f"{trade.price_cents / 100:.2f}"])
    use = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{n}.py",
           "files": {"trade_history.csv": f"use-cases/files/{n}/trade_history.csv"}}
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(use, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, **spec), encoding="utf-8")
    got = wash.audit(n)
    want = [(s.realized_cents, s.disallowed_cents) for s in case.sales]
    assert [(r, x) for _, _, r, x in got] == want and sum(r for r, _ in want) == case.total_realized_cents, (n, got, want)
    print(n, wash.answer(n))


def wrong(n, *, window=30, earlier_only=False, same_buy=True, no_carry=False, reuse=False, any_symbol=False):
    """The audit's lines under one plausible mistake."""
    rows = wash.trades(n)
    shares = [{"symbol": s, "day": d, "buy": i, "basis": p, "sold": False, "absorbed": False}
              for i, (d, _, side, s, c, p) in enumerate(rows) if side == "Bought" for _ in range(c)]
    out, total = [], 0
    for day, when, side, symbol, count, price in rows:
        if side != "Sold":
            continue
        held = [s for s in shares if s["symbol"] == symbol and s["day"] < day and not s["sold"]]
        sold = held[:count]
        for share in sold:
            share["sold"] = True
        buys = {s["buy"] for s in sold}
        realized = disallowed = 0
        for share in sold:
            gain = price - share["basis"]
            twin = None
            if gain < 0:
                twin = next((s for s in shares if (any_symbol or s["symbol"] == symbol) and abs(s["day"] - day) <= window
                             and not s["sold"] and (reuse or not s["absorbed"]) and not (earlier_only and s["day"] > day)
                             and (same_buy or s["buy"] not in buys)), None)
            if twin is None:
                realized += gain
            else:
                if not no_carry:
                    twin["basis"] -= gain
                twin["absorbed"] = True
                disallowed -= gain
        total += realized
        out.append(f"{when} {symbol} {wash.money(realized)} {wash.money(disallowed)}")
    return out + [f"Total: {wash.money(total)}"]


MISTAKES = {"window 29": {"window": 29}, "window 31": {"window": 31}, "earlier buys only": {"earlier_only": True},
            "not the sold lot's own unsold shares": {"same_buy": False}, "basis not raised": {"no_carry": True},
            "a share absorbs many losses": {"reuse": True}, "any stock replaces": {"any_symbol": True}}
for name, mistake in MISTAKES.items():
    changed = [n for n in CASES if wrong(n, **mistake) != wash.answer(n)]
    print(f"{name}: changes cases {changed}")
    assert changed, name
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
