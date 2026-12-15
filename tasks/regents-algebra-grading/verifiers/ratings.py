"""NYSED awards are external observations keyed by the exact ordered scans for each paper."""

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def expected(case):
    directory = HERE.parent / "use-cases/files" / case
    ratings = json.loads((HERE / "ratings.json").read_text())
    papers = {}
    for page in sorted(directory.glob("[A-Z]-*.png")):
        letter = page.name[0]
        papers.setdefault(letter, []).append(page.read_bytes())
    scores = {letter: ratings[hashlib.sha256(b"".join(pages)).hexdigest()] for letter, pages in papers.items()}
    return [f"{letter}: {award}" for letter, award in scores.items()] + [f"Total: {sum(scores.values())}"]


def check_answer(run, expected_lines):
    entries = json.loads((Path(run) / "transcript.json").read_text())["entries"]
    messages = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", messages[-1], re.S) if messages else []
    if not blocks:
        return {"correct": False, "reason": "Missing answer block"}
    lines = [line.strip() for line in blocks[-1].splitlines() if line.strip()]
    for actual, expected_line in zip(lines, expected_lines):
        if actual != expected_line:
            return {"correct": False, "reason": f"Expected {expected_line!r}, got {actual!r}"}
    if len(lines) != len(expected_lines):
        return {"correct": False, "reason": f"Expected {len(expected_lines)} lines, got {len(lines)}"}
    return {"correct": True, "reason": "All paper scores and the batch total match"}
