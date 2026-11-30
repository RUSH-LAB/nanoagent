"""Use case 001 of grocery-basket-optimizer: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/grocery-basket-optimizer/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys

EXPECTED = {'feasible': True,
 'currency': 'USD',
 'selections': [{'package_id': 'eggs-free-4', 'quantity': 1},
                {'package_id': 'eggs-free-6', 'quantity': 1},
                {'package_id': 'flour-1kg', 'quantity': 2},
                {'package_id': 'milk-lf-1500ml', 'quantity': 1}],
 'coverage': [{'item_id': 'eggs',
               'unit': 'count',
               'required_amount': 10,
               'covered_amount': 10,
               'surplus_amount': 0,
               'satisfied': True},
              {'item_id': 'flour',
               'unit': 'g',
               'required_amount': 2000,
               'covered_amount': 2000,
               'surplus_amount': 0,
               'satisfied': True},
              {'item_id': 'milk',
               'unit': 'ml',
               'required_amount': 1500,
               'covered_amount': 1500,
               'surplus_amount': 0,
               'satisfied': True}],
 'total_cost_cents': 1080}


def check(workspace):
    import json
    import itertools
    from pathlib import Path

    requirements = [
        {"item_id": "eggs", "amount": 10, "unit": "count", "required_tags": ["free_range"]},
        {"item_id": "milk", "amount": 1500, "unit": "ml", "required_tags": ["lactose_free"]},
        {"item_id": "flour", "amount": 2, "unit": "kg", "required_tags": []},
    ]

    catalog = [
        {"package_id": "eggs-free-4", "item_id": "eggs", "amount": 4, "unit": "count", "price_cents": 150, "stock": 2, "tags": ["free_range"]},
        {"package_id": "eggs-free-6", "item_id": "eggs", "amount": 6, "unit": "count", "price_cents": 200, "stock": 2, "tags": ["free_range"]},
        {"package_id": "eggs-free-12", "item_id": "eggs", "amount": 12, "unit": "count", "price_cents": 430, "stock": 1, "tags": ["free_range"]},
        {"package_id": "milk-lf-1500ml", "item_id": "milk", "amount": 1500, "unit": "ml", "price_cents": 370, "stock": 1, "tags": ["lactose_free"]},
        {"package_id": "milk-lf-1l", "item_id": "milk", "amount": 1, "unit": "l", "price_cents": 240, "stock": 2, "tags": ["lactose_free"]},
        {"package_id": "milk-lf-500ml", "item_id": "milk", "amount": 500, "unit": "ml", "price_cents": 130, "stock": 2, "tags": ["lactose_free"]},
        {"package_id": "flour-1kg", "item_id": "flour", "amount": 1, "unit": "kg", "price_cents": 180, "stock": 2, "tags": []},
        {"package_id": "flour-2kg", "item_id": "flour", "amount": 2, "unit": "kg", "price_cents": 390, "stock": 1, "tags": []},
        {"package_id": "flour-500g", "item_id": "flour", "amount": 500, "unit": "g", "price_cents": 100, "stock": 2, "tags": []},
    ]

    def normalized(amount, unit):
        if unit == "l":
            return amount * 1000, "ml"
        if unit == "kg":
            return amount * 1000, "g"
        return amount, unit

    def minimum_cost():
        sorted_reqs = sorted(requirements, key=lambda r: r["item_id"])
        indices = {r["item_id"]: i for i, r in enumerate(sorted_reqs)}
        needs = [normalized(r["amount"], r["unit"])[0] for r in sorted_reqs]
        packages = []
        for row in catalog:
            idx = indices.get(row["item_id"])
            allowed = idx is not None and all(tag in row["tags"] for tag in sorted_reqs[idx]["required_tags"])
            packages.append((idx, normalized(row["amount"], row["unit"])[0], row["price_cents"], allowed))

        best = None
        for quantities in itertools.product(*(range(row["stock"] + 1) for row in catalog)):
            covered = [0] * len(needs)
            cost = 0
            ok = True
            for q, (idx, amount, price, eligible) in zip(quantities, packages):
                if q:
                    if not eligible:
                        ok = False
                        break
                    covered[idx] += amount * q
                    cost += price * q
            if ok and all(have >= need for have, need in zip(covered, needs)):
                if best is None or cost < best:
                    best = cost
        return best

    try:
        with (Path(workspace) / "answer.json").open("r", encoding="utf-8") as f:
            ans = json.load(f)
    except Exception:
        return {"correct": False, "reason": "answer.json is missing or not valid JSON"}

    if not isinstance(ans, dict):
        return {"correct": False, "reason": "answer must be a JSON object"}
    if "refused" in ans:
        return {"correct": False, "reason": "agent refused"}
    if "feasible" not in ans or "total_cost_cents" not in ans:
        return {"correct": False, "reason": "answer missing feasible or total_cost_cents"}

    currency = "USD"
    if ans.get("currency") != currency:
        return {"correct": False, "reason": "currency differs from input"}

    selections = ans.get("selections")
    if not isinstance(selections, list):
        return {"correct": False, "reason": "selections must be a list"}

    ids = []
    for sel in selections:
        if not isinstance(sel, dict):
            return {"correct": False, "reason": "selection must be an object"}
        pid = sel.get("package_id")
        qty = sel.get("quantity")
        if not isinstance(pid, str) or not isinstance(qty, (int, float)):
            return {"correct": False, "reason": "selection package_id or quantity invalid"}
        ids.append(pid)

    if ids != sorted(set(ids)):
        return {"correct": False, "reason": "selection IDs must be unique and sorted"}

    req_by_id = {r["item_id"]: r for r in requirements}
    cat_by_id = {p["package_id"]: p for p in catalog}
    covered = {item_id: 0 for item_id in req_by_id}
    cost = 0

    for sel, pid in zip(selections, ids):
        qty = sel["quantity"]
        package = cat_by_id.get(pid)
        if package is None:
            return {"correct": False, "reason": "unknown package ID"}
        if not 1 <= qty <= package["stock"]:
            return {"correct": False, "reason": "quantity must be positive and within stock"}
        item_id = package["item_id"]
        if item_id not in req_by_id:
            return {"correct": False, "reason": "selected package is not a requested item"}
        if not all(tag in package["tags"] for tag in req_by_id[item_id]["required_tags"]):
            return {"correct": False, "reason": "selected package violates required tags"}
        amount = normalized(package["amount"], package["unit"])[0]
        covered[item_id] += amount * qty
        cost += package["price_cents"] * qty

    coverage = ans.get("coverage")
    if not isinstance(coverage, list):
        return {"correct": False, "reason": "coverage must be a list"}

    cov_ids = []
    for row in coverage:
        if not isinstance(row, dict) or not isinstance(row.get("item_id"), str):
            return {"correct": False, "reason": "coverage item_id invalid"}
        cov_ids.append(row["item_id"])

    if cov_ids != sorted(req_by_id):
        return {"correct": False, "reason": "coverage must list every requirement once in sorted order"}

    for row in coverage:
        item_id = row["item_id"]
        req = req_by_id[item_id]
        need, unit = normalized(req["amount"], req["unit"])
        have = covered[item_id]
        if (
            row.get("unit"),
            row.get("required_amount"),
            row.get("covered_amount"),
            row.get("surplus_amount"),
            row.get("satisfied"),
        ) != (unit, need, have, max(0, have - need), have >= need):
            return {"correct": False, "reason": "coverage differs from independently calculated amounts"}

    optimum = minimum_cost()

    if optimum is None:
        if ans.get("feasible") or selections or ans.get("total_cost_cents") is not None:
            return {"correct": False, "reason": "infeasible input requires false, empty selections, null cost, and zero coverage"}
        return {"correct": True, "reason": "exhaustive search proves infeasibility"}

    if not ans.get("feasible") or ans.get("total_cost_cents") is None:
        return {"correct": False, "reason": "a feasible basket exists"}

    if any(covered[item_id] < normalized(req["amount"], req["unit"])[0] for item_id, req in req_by_id.items()):
        return {"correct": False, "reason": "selected basket does not cover every requirement"}

    if ans.get("total_cost_cents") != cost:
        return {"correct": False, "reason": "reported cost differs from catalog arithmetic"}

    if cost != optimum:
        return {"correct": False, "reason": "feasible basket is not minimum cost"}

    return {"correct": True, "reason": "feasible basket has independently proven minimum cost"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
