"""The replay rules, in code: ordering, rejection, FIFO lots and the risk statistics."""

import math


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
