"""What every thrift-markdown verifier shares: the shop's tagged-items export read into the student's items (tag
dates as day numbers), the shop's markdown rules as SKILL.md states them read by the student's parse_markdown, each
item priced by the student's rules.price_line with the colour of the week the volunteer names, and the check of the
final reply. Every case's tag dates move with the run: the export is read as a run on ``today`` gives it."""

import csv
import json
import re
from datetime import date
from pathlib import Path

from rules import parse_markdown, price_line
from rundate import render

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
EPOCH = date(2000, 1, 1)
# SKILL.md's rules: 0% to 13 days, 25% to 27, 50% to 41, pulled at 42; colour of the week 50% off; never under 0.50.
RULES = {"bands": [{"max_age": 13, "percent": 0}, {"max_age": 27, "percent": 25}, {"max_age": 41, "percent": 50}],
         "pull_age": 42, "color_percent": 50, "minimum_price": "0.50"}


def price_lines(case, today, colour):
    """One line per item in the export's order, priced on today (the run's date): 'ITEM price', or 'ITEM pull'."""
    markdown, problem = parse_markdown(RULES)
    if problem:
        raise ValueError(problem)
    rows = list(csv.DictReader(render((FILES / case / "tagged_items.csv").read_text(encoding="utf-8"), today).splitlines()))
    store = {"markdown": markdown, "query_day": (today - EPOCH).days}
    lines = []
    for row in rows:
        dollars, cents = row["Price"].split(".")
        item = (row["Item"], row["Tag Colour"].lower(), int(dollars) * 100 + int(cents),
                (date.fromisoformat(row["Date Tagged"]) - EPOCH).days)
        name, status, price = price_line(item, store, colour)
        lines.append(f"{name} {'pull' if status == 'PULLED' else price}")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_prices(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for i, want in enumerate(expected_lines):
        got = lines[i] if i < len(lines) else "nothing"
        if got != want:
            return {"correct": False, "reason": f"line {i + 1} of the answer is {got} where it should be {want}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines {lines[len(expected_lines):]}"}
    return {"correct": True, "reason": "every item's price or pull matches the markdown rules"}
