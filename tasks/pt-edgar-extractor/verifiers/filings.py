"""What every pt-edgar-extractor verifier shares: the student's answer key (src/plugin/data.py ANSWERS, whose values
were chosen first and each filing's text rendered from them; each case's file is that text verbatim), and the
reply's three lines checked."""

import json
import re
from pathlib import Path

# filing: (revenue, net income, total assets) in US dollars, None where the excerpt has no such line
ANSWERS = {
    "f1": (4218330000, 312480000, 9870204000),  # Northwind Cartography 10-K
    "f2": (18452000000, 1907000000, 41330000000),  # Lakeside Turbine Holdings 10-K, years in reverse order
    "f3": (866240000, -54307000, 1204990000),  # Quill & Anchor Media 10-K, a loss in parentheses
    "f5": (7310000000, 402000000, None),  # Redwood Signal Systems 10-K, no balance sheet
    "f6": (1503220000, -8915000, 5640110000),  # Cobalt Ridge Logistics 10-Q, three-month column
}


def answer(filing):
    revenue, income, assets = ANSWERS[filing]
    return [f"{label}: {'none' if value is None else value}"
            for label, value in (("Revenue", revenue), ("Net income", income), ("Total assets", assets))]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    if got == expected:
        return {"correct": True, "reason": "all three figures are right"}
    for want, have in zip(expected, got):
        if want != have:
            return {"correct": False, "reason": f"the answer has {have!r} where {want!r} belongs"}
    return {"correct": False, "reason": f"the answer is {got}, not the three lines {expected}"}
