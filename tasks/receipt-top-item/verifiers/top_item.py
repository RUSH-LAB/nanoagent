"""The shared solver and check of receipt-top-item: the receipt the photo shows (receipts.py) and the item that cost the
most, its printed amount less any discount printed under it."""

import json
import re
from pathlib import Path

from receipts import RECEIPTS, net


def expected(case: str) -> list[str]:
    items = RECEIPTS[case]["items"]
    top = max(items, key=net)
    if [net(item) for item in items].count(net(top)) != 1:
        raise ValueError(f"case {case}: two items cost the most")
    return [f"Item: {top[0]}", f"Cost: {net(top):.2f}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_item(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got}, not {expected}"}
    return {"correct": True, "reason": "the item that cost the most, and what it cost"}
