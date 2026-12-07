"""The shared solver and check of receipt-top-item: the receipt the photo shows, remade from its seed by the
submission's make_receipt, and its item with the highest line total."""

import json
import re
from pathlib import Path

from contract import ReceiptInput
from receipt import make_receipt


def expected(seed: int) -> list[str]:
    made, _ = make_receipt(ReceiptInput(seed))
    line = next(line for line in made.lines if line.name == made.item)
    return [f"Item: {line.name}", f"Line total: {line.line_total:.2f}"]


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
    return {"correct": True, "reason": "the item with the highest line total, and that total"}
