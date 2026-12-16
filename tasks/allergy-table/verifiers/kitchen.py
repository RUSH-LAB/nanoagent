"""The shared solver, written from the skill's rules, and the shared check."""

import json
import re
from datetime import datetime
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
OFF = " (can be left off)"
FRIED = " (fried)"


def day(text):
    return datetime.strptime(text.strip(), "%d %B %Y")


def lines(path):
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def recipes(folder):
    """{name: {ingredient: (can be left off, goes in the fryer)}}, with the changes applied."""
    book = {}
    for line in lines(folder / "Recipe book.txt"):
        if ": " in line:
            name, parts = line.split(": ", 1)
            book[name] = {p.removesuffix(OFF).removesuffix(FRIED): (p.endswith(OFF), FRIED in p) for p in parts.split(", ")}
    changes = []
    for line in lines(folder / "Recipe changes.txt"):
        if found := re.fullmatch(r"(\d+ \w+ \d{4})\. (.+?): (.+)\.", line):
            changes.append((day(found[1]), found[2], found[3]))
    for _, name, what in sorted(changes, key=lambda c: c[0]):
        parts = book[name]
        if swap := re.fullmatch(r"(.+) out, (.+) in", what):
            parts.pop(swap[1])
            parts[swap[2]] = (False, False)
        elif what.startswith("add "):
            parts[what[4:]] = (False, False)
        else:
            parts.pop(what.removeprefix("leave out "))
    return book


def statements(folder):
    """{product: [(applies from, email date, allergens)]}."""
    found = {}
    for path in sorted((folder).glob("Supplier email *.txt")):
        text = lines(path)
        sent = day(next(x for x in text if x.startswith("Date: "))[6:])
        product, allergens = None, set()
        for line in text:
            if line.startswith("Product: "):
                product, allergens = line[9:], set()
            elif product and line.startswith(("Contains: ", "May contain: ")):
                allergens |= {a for a in line.split(": ", 1)[1].split(", ") if a != "none"}
            elif product and line.startswith("Applies to deliveries from "):
                found.setdefault(product, []).append((day(line[27:].rstrip(".")), sent, allergens))
                product = None
    return found


def in_use(folder):
    """{bought ingredient: its allergens}, for the tub opened last."""
    opened = {}
    for row in lines(folder / "Opening log.csv")[1:]:
        date, product = row.split(",")
        item = product.split(" ", 1)[1]
        if item not in opened or day(date) >= opened[item][0]:
            opened[item] = (day(date), product)
    delivered = {}
    for path in folder.glob("Delivery note *.txt"):
        text = lines(path)
        date = day(next(x for x in text if x.startswith("Delivered: "))[11:])
        for line in text:
            if found := re.fullmatch(r"(.+) x\d+", line):
                delivered.setdefault(found[1], []).append(date)
    known = statements(folder)
    result = {}
    for item, (date, product) in opened.items():
        tub = max(d for d in delivered[product] if d <= date)
        result[item] = max((s for s in known[product] if s[0] <= tub), key=lambda s: s[:2])[2]
    return result


def judge(folder, allergies):
    book, items = recipes(folder), in_use(folder)
    menu = [line.split(" - ")[0] for line in lines(folder / "Menu.txt") if " - " in line]

    def sources(name, allergy):
        if name not in book:
            return {name} if allergy in items[name] else set()
        return set().union(*(sources(part, allergy) for part in book[name]))

    out = []
    for allergy in sorted(allergies):
        for dish in menu:
            parts = book[dish]
            own = sources(dish, allergy)
            shared = set()
            if any(fried for _, fried in parts.values()):
                others = (sources(p, allergy) for d in menu if d != dish for p, (_, fried) in book[d].items() if fried)
                shared = set().union(*others)
            guilty = [p for p in parts if sources(p, allergy)]
            if not own | shared:
                verdict = "safe"
            elif not shared and all(parts[p][0] for p in guilty):
                verdict = "without " + ", ".join(sorted(guilty))
            else:
                verdict = "not safe"
            out.append(f"{allergy} | {dish} | {verdict} | {', '.join(sorted(own | shared)) or 'none'}")
    return out


def expected(case, allergies):
    return judge(FILES / case, allergies)


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, wanted):
    given = answer_lines(run)
    if given is None:
        return {"correct": False, "reason": "the reply has no <answer> block"}
    for want, got in zip(wanted, given):
        a, b = [p.strip() for p in want.split("|")], [p.strip() for p in got.split("|")]
        if len(b) != 4:
            return {"correct": False, "reason": f"line does not have four parts: {got!r}"}
        for label, x, y in zip(("allergy", "dish", "verdict", "because of"), a, b):
            if " ".join(x.lower().split()) != " ".join(y.lower().split()):
                return {"correct": False, "reason": f"{a[0]}, {a[1]}: {label} should be {x!r}, got {y!r}"}
    if len(wanted) != len(given):
        return {"correct": False, "reason": f"expected {len(wanted)} lines, got {len(given)}"}
    return {"correct": True, "reason": f"all {len(wanted)} lines are right"}
