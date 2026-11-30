"""Use case 001 of grocery-basket-optimizer: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/grocery-basket-optimizer/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import json
import sys
from pathlib import Path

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

    try:
        with open(Path(workspace) / "answer.json", "r", encoding="utf-8") as f:
            answer = json.load(f)
    except Exception as exc:
        return {"correct": False, "reason": "missing or invalid answer.json: " + str(exc)}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "answer was refused"}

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

    sorted_req = sorted(requirements, key=lambda r: r["item_id"])
    req_ids = [r["item_id"] for r in sorted_req]
    req_by_id = {r["item_id"]: r for r in sorted_req}
    need_by_id = {}
    for r in sorted_req:
        amount, unit = normalized(r["amount"], r["unit"])
        need_by_id[r["item_id"]] = amount

    needs = [need_by_id[r["item_id"]] for r in sorted_req]
    indices = {r["item_id"]: i for i, r in enumerate(sorted_req)}

    packages = []
    for p in catalog:
        index = indices.get(p["item_id"])
        eligible = index is not None and all(
            tag in p["tags"] for tag in sorted_req[index]["required_tags"]
        )
        amount, unit = normalized(p["amount"], p["unit"])
        packages.append((index, amount, p["price_cents"], eligible))

    optimum = None
    for quantities in itertools.product(*(range(p["stock"] + 1) for p in catalog)):
        covered = [0] * len(needs)
        cost = 0
        ok = True
        for qty, (index, amount, price, eligible) in zip(quantities, packages):
            if qty:
                if not eligible:
                    ok = False
                    break
                covered[index] += qty * amount
                cost += qty * price
        if ok and all(have >= need for have, need in zip(covered, needs)):
            if optimum is None or cost < optimum:
                optimum = cost

    def wrong(reason):
        return {"correct": False, "reason": reason}

    if "currency" not in answer or answer["currency"] != "USD":
        return wrong("currency differs from input")
    if "feasible" not in answer or not isinstance(answer["feasible"], bool):
        return wrong("feasible must be a boolean")
    if "total_cost_cents" not in answer:
        return wrong("total_cost_cents is missing")

    feasible = answer["feasible"]
    total = answer["total_cost_cents"]
    selections = answer.get("selections")
    coverage_rows = answer.get("coverage")

    if not isinstance(selections, list):
        return wrong("selections must be a list")
    if not isinstance(coverage_rows, list):
        return wrong("coverage must be a list")

    if optimum is None:
        if feasible or selections or total is not None:
            return wrong("infeasible input requires false, empty selections, null cost, and zero coverage")

        for row in coverage_rows:
            if not isinstance(row, dict):
                return wrong("coverage entry must be an object")
            for field in ("required_amount", "covered_amount", "surplus_amount"):
                val = row.get(field)
                if not isinstance(val, int) or isinstance(val, bool):
                    return wrong("coverage " + field + " must be an integer")
            if not isinstance(row.get("satisfied"), bool):
                return wrong("coverage satisfied must be a boolean")

        if [row.get("item_id") for row in coverage_rows] != req_ids:
            return wrong("coverage must list every requirement once in sorted order")

        for row in coverage_rows:
            req = req_by_id[row["item_id"]]
            need, unit = normalized(req["amount"], req["unit"])
            if (
                row.get("unit"),
                row.get("required_amount"),
                row.get("covered_amount"),
                row.get("surplus_amount"),
                row.get("satisfied"),
            ) != (unit, need, 0, 0, False):
                return wrong("coverage differs from independently calculated amounts")

        return {"correct": True, "reason": "exhaustive search proves infeasibility"}

    if not feasible:
        return wrong("a feasible basket exists")
    if total is None:
        return wrong("a feasible basket exists")
    if not isinstance(total, int) or isinstance(total, bool):
        return wrong("total_cost_cents must be an integer")

    catalog_by_id = {p["package_id"]: p for p in catalog}
    covered = {item_id: 0 for item_id in need_by_id}
    cost = 0
    selected_ids = []

    for selection in selections:
        if not isinstance(selection, dict):
            return wrong("selection must be an object")
        pid = selection.get("package_id")
        qty = selection.get("quantity")

        if pid not in catalog_by_id:
            return wrong("unknown package ID " + str(pid))

        package = catalog_by_id[pid]

        if (
            not isinstance(qty, int)
            or isinstance(qty, bool)
            or not (1 <= qty <= package["stock"])
        ):
            return wrong("quantity must be a positive integer within stock")

        if package["item_id"] not in req_by_id:
            return wrong("selected package is not a requested item")

        required_tags = req_by_id[package["item_id"]]["required_tags"]
        if not all(tag in package["tags"] for tag in required_tags):
            return wrong("selected package violates required tags")

        selected_ids.append(pid)
        amount, unit = normalized(package["amount"], package["unit"])
        covered[package["item_id"]] += qty * amount
        cost += qty * package["price_cents"]

    if selected_ids != sorted(set(selected_ids)):
        return wrong("selection IDs must be unique and sorted")

    for row in coverage_rows:
        if not isinstance(row, dict):
            return wrong("coverage entry must be an object")
        for field in ("required_amount", "covered_amount", "surplus_amount"):
            val = row.get(field)
            if not isinstance(val, int) or isinstance(val, bool):
                return wrong("coverage " + field + " must be an integer")
        if not isinstance(row.get("satisfied"), bool):
            return wrong("coverage satisfied must be a boolean")

    if [row.get("item_id") for row in coverage_rows] != req_ids:
        return wrong("coverage must list every requirement once in sorted order")

    for row in coverage_rows:
        req = req_by_id[row["item_id"]]
        need, unit = normalized(req["amount"], req["unit"])
        have = covered[row["item_id"]]
        if (
            row.get("unit"),
            row.get("required_amount"),
            row.get("covered_amount"),
            row.get("surplus_amount"),
            row.get("satisfied"),
        ) != (unit, need, have, max(0, have - need), have >= need):
            return wrong("coverage differs from independently calculated amounts")

    if any(covered[item] < need for item, need in need_by_id.items()):
        return wrong("selected basket does not cover every requirement")

    if total != cost:
        return wrong("reported cost differs from catalog arithmetic")
    if cost != optimum:
        return wrong("feasible basket is not minimum cost")

    return {"correct": True, "reason": "feasible basket has independently proven minimum cost"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
