"""Write grocery-basket-optimizer's search-result files, verifiers and use cases; check that every plausible mistake
changes some case. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import itertools
import json
import sys
from pathlib import Path

TASK = Path.cwd() / "tasks/grocery-basket-optimizer"
sys.path.insert(0, str(TASK / "verifiers"))
import grocery  # noqa: E402


def listing(*searches):
    parts = []
    for search, items in searches:
        blocks = []
        for name, price, labels, limit in items:
            blocks.append("\n".join([name, price, *([" · ".join(labels)] if labels else []), f"Limit {limit} per order"]))
        parts.append(f'Results for "{search}"\n\n' + "\n\n".join(blocks))
    return "\n\n".join(parts) + "\n"


CASES = {
    "001": ("search-results.txt",
            "Doing the grocery order for this weekend's baking. I need 10 free-range eggs, 1.5 litres of lactose-free milk and 2 kg of flour. I copied what the app shows into the attached file, they've got per-order limits on a lot of things this week. What's the cheapest way to get it all?",
            [("eggs", 10, "count", ["Free range"]), ("milk", 1500, "ml", ["Lactose free"]), ("flour", 2000, "g", [])],
            listing(("eggs", [("Happy Hen Free Range Eggs, 4 ct", "$1.50 · $0.38/ct", ["Free range"], 2),
                              ("Happy Hen Free Range Eggs, 6 ct", "$2.00 · $0.33/ct", ["Free range"], 2),
                              ("Happy Hen Free Range Eggs, 12 ct", "$4.30 · $0.36/ct", ["Free range"], 1),
                              ("Sunny Farm Large White Eggs, 12 ct", "$2.90 · $0.24/ct", [], 2)]),
                    ("milk", [("Meadow Lactose Free Milk, 1.5 L", "$3.70 · $2.47/L", ["Lactose free"], 1),
                              ("Meadow Lactose Free Milk, 1 L", "$2.40 · $2.40/L", ["Lactose free"], 2),
                              ("Meadow Lactose Free Milk, 500 ml", "$1.30 · $2.60/L", ["Lactose free"], 2),
                              ("Meadow Whole Milk, 2 L", "$2.10 · $1.05/L", [], 3)]),
                    ("flour", [("Mill House Plain Flour, 1 kg", "$1.80 · $1.80/kg", [], 2),
                               ("Mill House Plain Flour, 2 kg", "$3.90 · $1.95/kg", [], 1),
                               ("Mill House Plain Flour, 500 g", "$1.00 · $2.00/kg", [], 2)]))),
    "002": ("basket.txt",
            "Pasta night for eight on Friday. I need 1.5 kg of penne, 1.2 kg of organic chopped tomatoes and 200 g of vegetarian hard cheese, one of the guests is vegetarian so no actual parmesan. The supermarket's search results are in basket.txt. Which should I buy to spend the least?",
            [("penne", 1500, "g", []), ("chopped tomatoes", 1200, "g", ["Organic"]), ("hard cheese", 200, "g", ["Vegetarian"])],
            listing(("penne", [("Penne Rigate, 500 g", "£0.75 · £1.50/kg", [], 4),
                               ("Penne Rigate, 1 kg", "£1.30 · £1.30/kg", [], 1),
                               ("Penne Rigate, 3 kg", "£2.00 · £0.67/kg", [], 1),
                               ("Organic Penne, 500 g", "£1.10 · £2.20/kg", ["Organic"], 2)]),
                    ("chopped tomatoes", [("Organic Chopped Tomatoes, 400 g", "£0.95 · £2.38/kg", ["Organic"], 3),
                                          ("Organic Chopped Tomatoes, 800 g", "£1.70 · £2.13/kg", ["Organic"], 2),
                                          ("Chopped Tomatoes, 400 g", "£0.45 · £1.13/kg", [], 3)]),
                    ("hard cheese", [("Parmigiano Reggiano, 200 g", "£3.50 · £17.50/kg", [], 2),
                                     ("Vegetarian Italian Hard Cheese, 150 g", "£2.20 · £14.67/kg", ["Vegetarian"], 2),
                                     ("Vegetarian Italian Hard Cheese, 250 g", "£3.30 · £13.20/kg", ["Vegetarian"], 1)]))),
    "003": ("delivery-app.txt",
            "For Saturday's party we need 12 litres of sparkling water and 5 kg of ice. Can I get it all in one delivery order, and if so what's cheapest? Listings attached.",
            [("sparkling water", 12000, "ml", []), ("ice", 5000, "g", [])],
            listing(("sparkling water", [("Fizz Sparkling Water, 1.5 L", "$1.20 · $0.80/L", [], 4),
                                         ("Fizz Sparkling Water, 2 L", "$1.50 · $0.75/L", [], 2)]),
                    ("ice", [("Party Ice, 2 kg", "$2.50 · $1.25/kg", [], 3)]))),
    "004": ("office-order.txt",
            "Restocking the office kitchen. We need 3 kg of Fairtrade coffee beans (company policy) and 6 litres of semi-skimmed milk. Cheapest way to do it from these results?",
            [("coffee beans", 3000, "g", ["Fairtrade"]), ("semi-skimmed milk", 6000, "ml", [])],
            listing(("coffee beans", [("House Blend Beans, 1 kg", "$14.00 · $14.00/kg", ["Fairtrade"], 2),
                                      ("House Blend Beans, 500 g", "$7.50 · $15.00/kg", ["Fairtrade"], 4),
                                      ("Espresso Beans, 2.5 kg", "$33.00 · $13.20/kg", ["Fairtrade"], 1),
                                      ("Roastery Beans, 1 kg", "$11.00 · $11.00/kg", [], 3)]),
                    ("semi-skimmed milk", [("Semi-Skimmed Milk, 2 L", "$2.40 · $1.20/L", [], 2),
                                           ("Semi-Skimmed Milk, 1 L", "$1.30 · $1.30/L", [], 4),
                                           ("Semi-Skimmed Milk, 500 ml", "$0.80 · $1.60/L", [], 2)]))),
    "005": ("results.txt",
            "My mum's staying for a week and she only eats eggs that are both organic and free range, and her oats have to be gluten free. So I need 18 eggs and 1 kg of oats. I saved the search results, what should I order?",
            [("eggs", 18, "count", ["Organic", "Free range"]), ("oats", 1000, "g", ["Gluten free"])],
            listing(("eggs", [("Green Acre Organic Free Range Eggs, 6 ct", "$3.20 · $0.53/ct", ["Organic", "Free range"], 3),
                              ("Green Acre Organic Free Range Eggs, 12 ct", "$6.60 · $0.55/ct", ["Organic", "Free range"], 1),
                              ("Happy Hen Free Range Eggs, 12 ct", "$3.90 · $0.33/ct", ["Free range"], 2),
                              ("Valley Organic Eggs, 10 ct", "$4.00 · $0.40/ct", ["Organic"], 2)]),
                    ("oats", [("Gluten Free Porridge Oats, 500 g", "$2.80 · $5.60/kg", ["Gluten free"], 3),
                              ("Gluten Free Porridge Oats, 1 kg", "$5.80 · $5.80/kg", ["Gluten free"], 1),
                              ("Porridge Oats, 1 kg", "$1.60 · $1.60/kg", [], 2)]))),
}


def cheapest(listed, needs, mistake=None):
    """The minimal cost (or None) under a mistaken reading; items are independent, so each is enumerated alone."""
    total = 0
    for item, amount, _, labels in needs:
        tags = {grocery.slug(label) for label in labels}
        usable = [p for p in listed if p["item"] == item and (
            mistake == "labels-ignored" or tags <= set(p["labels"]) or (mistake == "any-label" and tags & set(p["labels"])))]
        best = None
        for quantities in itertools.product(*(range((9 if mistake == "no-limits" else p["limit"]) + 1) for p in usable)):
            covered = sum(q * p["amount"] for q, p in zip(quantities, usable))
            if covered < amount or (mistake == "no-overbuy" and covered > amount):
                continue
            cost = sum(q * p["cents"] for q, p in zip(quantities, usable))
            best = cost if best is None or cost < best else best
        if best is None:
            return None
        total += best
    return total


def greedy(listed, needs):
    """Cheapest per unit first, as many as allowed, until covered."""
    total = 0
    for item, amount, _, labels in needs:
        tags = {grocery.slug(label) for label in labels}
        left = amount
        for p in sorted((p for p in listed if p["item"] == item and tags <= set(p["labels"])), key=lambda p: p["cents"] / p["amount"]):
            while left > 0 and p["limit"]:
                left -= p["amount"]
                total += p["cents"]
                p = {**p, "limit": p["limit"] - 1}
        if left > 0:
            return None
    return total


MISTAKES = ["labels-ignored", "any-label", "no-limits", "no-overbuy", "greedy-unit-price"]
VERIFIER = '''"""Use case {n} of grocery-basket-optimizer: the cheapest order from {name}."""

from grocery import check_order, expected

# What the prompt asks for: (search, amount, unit (count, g or ml), labels every product must have).
NEEDS = {needs!r}
EXPECTED = expected("{n}", {name!r}, NEEDS)


def check(run):
    return check_order(run, "{n}", {name!r}, NEEDS, EXPECTED)
'''
caught = {mistake: [] for mistake in MISTAKES}
for n, (name, prompt, needs, text) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")
    want = grocery.expected(n, name, needs)
    listed = grocery.products(text)
    right = cheapest(listed, needs)
    assert (right is None and want == ["Not possible"]) or want[-1].endswith(f"{right // 100}.{right % 100:02d}"), (n, want, right)
    print(n, " | ".join(want))
    for mistake in MISTAKES:
        got = greedy(listed, needs) if mistake == "greedy-unit-price" else cheapest(listed, needs, mistake)
        if got != right:
            caught[mistake].append(n)
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, name=name, needs=needs), encoding="utf-8")
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {name: f"use-cases/files/{n}/{name}"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
for mistake, hits in caught.items():
    print(f"{mistake:18} caught by {', '.join(hits) or 'NONE'}")
    assert hits, mistake
