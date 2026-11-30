"""The allocation rules, in code: validity, and the best allocation by filling the highest scores first.

Position, sector and total limits nest (a position sits inside a sector inside the total), so filling tickers in
descending score order up to every cap is exactly optimal for a linear objective.
"""

import math


def is_valid(case):
    """The input rules: finite limits in range, no repeated ticker, finite scores."""
    limits = (case["max_position"], case["max_sector"], case["min_cash"])
    if not all(math.isfinite(value) for value in limits):
        return False
    if not (0 < case["max_position"] <= 1 and 0 < case["max_sector"] <= 1 and 0 <= case["min_cash"] <= 1):
        return False
    tickers = [row["ticker"] for row in case["universe"]]
    return len(set(tickers)) == len(tickers) and all(math.isfinite(row["score"]) for row in case["universe"])


def best(case):
    """(weights, cash, objective) of one optimal allocation, or None for an invalid case."""
    if not is_valid(case):
        return None
    budget = 1.0 - case["min_cash"]
    room = {}
    weights = {}
    for row in sorted(case["universe"], key=lambda r: (-r["score"], r["ticker"])):
        if row["score"] <= 0 or budget <= 1e-12:
            break
        left = room.setdefault(row["sector"], case["max_sector"])
        weight = max(0.0, min(case["max_position"], left, budget))
        if weight > 0:
            weights[row["ticker"]] = round(weight, 12)
            room[row["sector"]] = left - weight
            budget -= weight
    score = {row["ticker"]: row["score"] for row in case["universe"]}
    objective = sum(w * score[t] for t, w in weights.items())
    return weights, round(1.0 - sum(weights.values()), 12), round(objective, 12)
