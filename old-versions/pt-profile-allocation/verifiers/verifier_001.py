"""Use case 001 of pt-profile-allocation: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pt-profile-allocation/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'case': 'moderate',
 'status': 'ok',
 'weights': {'AAA': 0.2, 'BBB': 0.2, 'DDD': 0.2, 'III': 0.2, 'EEE': 0.1},
 'cash': 0.1}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import math
    from pathlib import Path

    TOLERANCE = 1e-6

    def is_number(x):
        return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)

    answer_path = Path(workspace) / "answer.json"
    try:
        with open(answer_path, "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json not found"}
    except json.JSONDecodeError:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(data, dict):
        return {"correct": False, "reason": "answer is not a JSON object"}
    if "refused" in data:
        return {"correct": False, "reason": "agent refused the task"}

    # Fixed case data
    case = "moderate"
    max_position = 0.2
    max_sector = 0.4
    min_cash = 0.1
    universe = [
        {"ticker": "AAA", "sector": "Tech", "score": 0.92},
        {"ticker": "BBB", "sector": "Tech", "score": 0.81},
        {"ticker": "CCC", "sector": "Tech", "score": 0.77},
        {"ticker": "DDD", "sector": "Health", "score": 0.66},
        {"ticker": "III", "sector": "Finance", "score": 0.55},
        {"ticker": "EEE", "sector": "Health", "score": 0.40},
        {"ticker": "FFF", "sector": "Energy", "score": 0.35},
        {"ticker": "GGG", "sector": "Energy", "score": 0.10},
        {"ticker": "JJJ", "sector": "Utilities", "score": 0.05},
        {"ticker": "HHH", "sector": "Finance", "score": -0.20},
    ]

    # Compute the optimal objective using the greedy fill (as per task instructions)
    score = {row["ticker"]: row["score"] for row in universe}
    sector_of = {row["ticker"]: row["sector"] for row in universe}
    stocks_sorted = sorted(universe, key=lambda x: -x["score"])
    invested = 0.0
    sector_totals = {}
    budget = 1.0 - min_cash
    greedy_weights = {}
    for s in stocks_sorted:
        if s["score"] <= 0:
            break
        ticker = s["ticker"]
        sector = s["sector"]
        room_sector = max_sector - sector_totals.get(sector, 0.0)
        room_budget = budget - invested
        max_add = min(max_position, room_sector, room_budget)
        if max_add <= 0:
            continue
        greedy_weights[ticker] = max_add
        sector_totals[sector] = sector_totals.get(sector, 0.0) + max_add
        invested += max_add
    best_objective = sum(w * score[t] for t, w in greedy_weights.items())

    # Basic answer structure
    required_keys = {"case", "status", "weights", "cash"}
    if not required_keys.issubset(data.keys()):
        missing = sorted(required_keys - set(data.keys()))
        return {"correct": False, "reason": f"missing keys: {missing}"}

    if data["case"] != case:
        return {"correct": False, "reason": f"case is {data['case']!r}, expected {case!r}"}
    if data["status"] != "ok":
        return {"correct": False, "reason": f"status is {data['status']!r}, expected 'ok' for a valid case"}

    weights = data["weights"]
    cash = data["cash"]
    if not isinstance(weights, dict):
        return {"correct": False, "reason": "weights is not a dict"}
    if not is_number(cash):
        return {"correct": False, "reason": "cash is not a finite number"}

    unknown = sorted(t for t in weights if t not in sector_of)
    if unknown:
        return {"correct": False, "reason": f"tickers not in universe: {unknown}"}

    # Check all weights are numbers and finite
    if not all(is_number(w) for w in weights.values()):
        return {"correct": False, "reason": "a weight is not a finite number"}

    # Hard constraints
    over = sorted(t for t, w in weights.items() if w > max_position + TOLERANCE)
    if over:
        return {"correct": False, "reason": f"weights above max_position: {over}"}

    sector_totals_ans = {}
    for t, w in weights.items():
        sector = sector_of[t]
        sector_totals_ans[sector] = sector_totals_ans.get(sector, 0.0) + w
    crowded = sorted(s for s, total in sector_totals_ans.items() if total > max_sector + TOLERANCE)
    if crowded:
        return {"correct": False, "reason": f"sector totals above cap: {crowded}"}

    if any(w < -TOLERANCE for w in weights.values()):
        return {"correct": False, "reason": "a weight is below 0"}

    invested = sum(weights.values())
    if cash < min_cash - TOLERANCE:
        return {"correct": False, "reason": f"cash {cash} is below the floor {min_cash}"}

    if abs(invested + cash - 1.0) > TOLERANCE:
        return {"correct": False, "reason": f"weights and cash sum to {invested + cash:.6f}, not 1"}

    objective = sum(weights[t] * score[t] for t in weights)
    if objective < best_objective - TOLERANCE:
        return {"correct": False, "reason": f"objective {objective:.6f} is below optimum {best_objective:.6f}"}

    return {"correct": True, "reason": "all checks passed"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
