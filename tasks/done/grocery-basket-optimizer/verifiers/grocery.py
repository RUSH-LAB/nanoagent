"""A grocery app's search results, copied to a text file, read into the student's BasketInput; the cheapest order is
decided by the student's minimum_cost, and the check accepts any order the skill allows at that cost.

The file holds one or more searches, each headed `Results for "<search>"`, then one block per product separated by
blank lines: the product's name and size ("Happy Hen Free Range Eggs, 6 ct", sizes in ct, g, kg, ml or L), its price
(the first amount on the line; a unit price may follow), any label lines, and "Limit N per order". A product counts
only towards the item it was found under.
"""

import itertools
import json
import re
from decimal import Decimal
from pathlib import Path

from basket import check_input, minimum_cost
from contract import BasketInput, Package, Requirement, Unit

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
CURRENCIES = {"$": "USD", "£": "GBP", "€": "EUR"}
SIZE = {"ct": (1, "count"), "g": (1, "g"), "kg": (1000, "g"), "ml": (1, "ml"), "L": (1000, "ml")}


def slug(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


def products(text: str) -> list[dict]:
    made, item = [], None
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        header = re.fullmatch(r'Results for "(.+)"', lines[0])
        if header:
            item, lines = header.group(1), lines[1:]
        if not lines:
            continue
        name = lines[0]
        size = re.fullmatch(r".+, ([\d.]+) (ct|g|kg|ml|L)", name)
        factor, unit = SIZE[size.group(2)]
        amount = Decimal(size.group(1)) * factor
        assert amount == int(amount), name
        price = re.match(r"([$£€])(\d+)\.(\d\d)\b", lines[1])
        limit = re.fullmatch(r"Limit (\d) per order", lines[-1])
        labels = [slug(label) for line in lines[2:-1] for label in line.split(" · ")]
        made.append({"name": name, "item": item, "amount": int(amount), "unit": unit, "symbol": price.group(1),
                     "cents": int(price.group(2)) * 100 + int(price.group(3)), "labels": labels, "limit": int(limit.group(1))})
    assert len({product["name"] for product in made}) == len(made)
    return made


def load(case: str, name: str, needs: list[tuple[str, int, str, list[str]]]):
    """The products and the student's BasketInput; needs are (search, amount, unit (count, g or ml), labels)."""
    listed = products((CASES / case / name).read_text(encoding="utf-8"))
    task = BasketInput(
        CURRENCIES[listed[0]["symbol"]],
        [Requirement(slug(item), amount, Unit(unit), [slug(label) for label in labels]) for item, amount, unit, labels in needs],
        [Package(f"p{index:02d}", slug(p["item"]), p["amount"], Unit(p["unit"]), p["cents"], p["limit"], p["labels"])
         for index, p in enumerate(listed)],
    )
    assert check_input(task)["valid"], check_input(task)
    return listed, task


def money(product_symbol: str, cents: int) -> str:
    return f"{product_symbol}{cents // 100}.{cents % 100:02d}"


def problems(task, quantities) -> str | None:
    """Why this order breaks the skill's rules (a product found for another item or without a label asked for, more
    than the limit, an item not covered), or None."""
    needs = {row.item_id: row for row in task.requirements}
    covered = dict.fromkeys(needs, 0)
    for package, quantity in zip(task.catalog, quantities):
        if not quantity:
            continue
        if quantity > package.stock:
            return f"it buys {quantity}, over the limit of {package.stock}"
        if package.item_id not in needs or not set(needs[package.item_id].required_tags) <= set(package.tags):
            return "it buys a product that does not count for what is needed"
        covered[package.item_id] += quantity * package.amount
    short = [item for item, row in needs.items() if covered[item] < row.amount]
    return f"it does not cover the {short[0]}" if short else None


def expected(case: str, name: str, needs) -> list[str]:
    """One cheapest order (quantity lines in the listing's order, then the total), or ["Not possible"]."""
    listed, task = load(case, name, needs)
    optimum, _ = minimum_cost(task)
    if optimum is None:
        return ["Not possible"]
    for quantities in itertools.product(*(range(p["limit"] + 1) for p in listed)):
        cost = sum(q * p["cents"] for q, p in zip(quantities, listed))
        if cost == optimum and problems(task, quantities) is None:
            lines = [f"{q} x {p['name']}" for q, p in zip(quantities, listed) if q]
            return [*lines, f"Total: {money(listed[0]['symbol'], cost)}"]
    raise AssertionError("minimum_cost found a basket the enumeration does not")


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_order(run, case: str, name: str, needs, want: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer>"}
    if want == ["Not possible"] or got == ["Not possible"]:
        right = got == want
        return {"correct": right, "reason": "right" if right else f"the answer is {got}, not {want}"}
    listed, task = load(case, name, needs)
    by_name = {p["name"]: index for index, p in enumerate(listed)}
    quantities = [0] * len(listed)
    for line in got[:-1]:
        found = re.fullmatch(r"(\d+) x (.+)", line)
        if not found or found.group(2) not in by_name or quantities[by_name[found.group(2)]] or int(found.group(1)) < 1:
            return {"correct": False, "reason": f"the answer's line {line!r} is not a quantity and a product listed once, such as {want[0]!r}"}
        quantities[by_name[found.group(2)]] = int(found.group(1))
    cost = sum(q * p["cents"] for q, p in zip(quantities, listed))
    total = f"Total: {money(listed[0]['symbol'], cost)}"
    if got[-1] != total:
        return {"correct": False, "reason": f"the answer ends {got[-1]!r}, but its items cost {total!r}"}
    why = problems(task, quantities)
    if why:
        return {"correct": False, "reason": f"the order {got} breaks a rule: {why}"}
    if got[-1] != want[-1]:
        return {"correct": False, "reason": f"the order costs {got[-1]!r}, but the cheapest costs {want[-1]!r}"}
    return {"correct": True, "reason": "a cheapest order"}
