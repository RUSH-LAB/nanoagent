"""The student's trade replay (src/plugin/rules.py: is_valid, row_ok and replay), a case's trades.csv read into its
log, the answer lines written from the report, and the check of the final reply's <answer> block."""

import csv
import json
import math
import re
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def is_valid(case):
    """The input rules: positive initial cash, unique trade ids, a positive final price for every traded ticker."""
    if not math.isfinite(case["initial_cash"]) or case["initial_cash"] <= 0:
        return False
    if any(not math.isfinite(p) or p <= 0 for p in case["final_prices"].values()):
        return False
    ids = [t["id"] for t in case["trades"]]
    return len(set(ids)) == len(ids) and all(t["ticker"] in case["final_prices"] for t in case["trades"])


def row_ok(t):
    return t["side"] in ("buy", "sell") and t["qty"] > 0 and t["price"] > 0 and t["fee"] >= 0


def replay(case):
    """The expected report as a plain dict, with status invalid-input and nulls for an invalid log."""
    if not is_valid(case):
        return {"status": "invalid-input", "positions": {}, "cash": None, "realized_pnl": None, "total_fees": None,
                "turnover": None, "hhi": None, "cash_exposure": None, "rejected_trade_ids": []}
    cash = float(case["initial_cash"])
    lots, rejected = {}, []
    realized = fees = notional = 0.0
    for t in sorted(case["trades"], key=lambda t: (t["date"], t["id"])):
        if not row_ok(t):
            rejected.append(t["id"])
            continue
        book = lots.setdefault(t["ticker"], [])
        if t["side"] == "buy":
            cost = t["qty"] * t["price"] + t["fee"]
            if cost > cash + 1e-9:
                rejected.append(t["id"])
                continue
            cash -= cost
            book.append([t["qty"], t["price"]])
        else:
            if t["qty"] > sum(q for q, _ in book):
                rejected.append(t["id"])
                continue
            cash += t["qty"] * t["price"] - t["fee"]
            left = t["qty"]
            while left > 0:  # the oldest lots first
                take = min(left, book[0][0])
                realized += take * (t["price"] - book[0][1])
                book[0][0] -= take
                left -= take
                if book[0][0] == 0:
                    book.pop(0)
        fees += t["fee"]
        notional += t["qty"] * t["price"]
    positions = {tk: sum(q for q, _ in book) for tk, book in lots.items() if sum(q for q, _ in book) > 0}
    value = {tk: q * case["final_prices"][tk] for tk, q in positions.items()}
    total = sum(value.values())
    return {
        "status": "ok",
        "positions": positions,
        "cash": cash,
        "realized_pnl": realized,
        "total_fees": fees,
        "turnover": notional / case["initial_cash"],
        "hhi": sum((v / total) ** 2 for v in value.values()) if total > 0 else None,
        "cash_exposure": cash / (cash + total),
        "rejected_trade_ids": sorted(rejected),
    }


def read_trades(case):
    with open(CASES / case / "trades.csv", newline="", encoding="utf-8") as handle:
        return [{"id": row["id"], "date": row["date"], "ticker": row["ticker"], "side": row["side"],
                 "qty": int(row["qty"]), "price": float(row["price"]), "fee": float(row["fee"])}
                for row in csv.DictReader(handle)]


def expected(case, initial_cash, final_prices):
    """The answer lines of the report: the status, then (for ok) positions, figures and rejected trades."""
    report = replay({"initial_cash": initial_cash, "final_prices": final_prices, "trades": read_trades(case)})
    if report["status"] != "ok":
        return ["Status: invalid-input"]
    hhi = "none" if report["hhi"] is None else f"{report['hhi']:.4f}"
    return [
        "Status: ok",
        *(f"Position: {ticker} {shares}" for ticker, shares in sorted(report["positions"].items())),
        f"Cash: {report['cash']:.2f}",
        f"Realized P&L: {report['realized_pnl']:.2f}",
        f"Fees: {report['total_fees']:.2f}",
        f"Turnover: {report['turnover']:.4f}",
        f"HHI: {hhi}",
        f"Cash exposure: {report['cash_exposure']:.4f}",
        f"Rejected: {', '.join(report['rejected_trade_ids']) or 'none'}",
    ]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [re.sub(r"\s+", " ", line.strip()) for line in found[-1].splitlines() if line.strip()] if found else None


def same(got, want):
    """Two answer lines agree; the rejected trades may come in any order, positions too (compared as sets)."""
    if want.startswith("Rejected: ") and got.startswith("Rejected: "):
        return sorted(re.split(r"\s*,\s*", got[10:])) == sorted(want[10:].split(", "))
    return got == want


def check_answer(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    positions = sorted(line for line in lines if line.startswith("Position: "))
    lines = [line for line in lines if not line.startswith("Position: ")]
    lines[1:1] = positions
    for index, want in enumerate(expected_lines):
        got = lines[index] if index < len(lines) else None
        if got is None or not same(got, want):
            return {"correct": False, "reason": f"the line {got!r} should be {want!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, expected {len(expected_lines)}"}
    return {"correct": True, "reason": "matches"}
