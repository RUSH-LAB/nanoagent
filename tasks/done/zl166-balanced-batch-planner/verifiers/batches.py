"""The student's exhaustive partition search (src/plugin/partition.py: solve_partition, _canonical, _output) on the
case's items, the answer lines written from it, and the check of the final reply's <answer> block, which accepts
any split with the least possible heaviest batch."""

import json
import re
from pathlib import Path


def _canonical(batches):
    return sorted((sorted(batch) for batch in batches), key=lambda batch: tuple(batch))


def best(items, batch_count):
    """The canonical optimal split of ``items`` ([(name, weight)]) into ``batch_count`` non-empty batches, or None
    when there are fewer items than batches."""
    if not 1 <= batch_count <= len(items):
        return None
    weights = dict(items)
    names = sorted(weights)
    found = None

    def visit(index, batches):
        nonlocal found
        if index == len(names):
            if len(batches) == batch_count:
                canonical = _canonical(batches)
                key = (max(sum(weights[name] for name in batch) for batch in canonical),
                       tuple(tuple(batch) for batch in canonical))
                if found is None or key < found:
                    found = key
            return
        name = names[index]
        for position in range(len(batches)):
            batches[position].append(name)
            visit(index + 1, batches)
            batches[position].pop()
        if len(batches) < batch_count:
            batches.append([name])
            visit(index + 1, batches)
            batches.pop()

    visit(0, [])
    return [list(batch) for batch in found[1]]


def expected(items, batch_count):
    """One `Batch: <names>` line per batch of the canonical optimum, then `Heaviest: <load>`; or `No split`."""
    split = best(items, batch_count)
    if split is None:
        return ["No split"]
    weights = dict(items)
    heaviest = max(sum(weights[name] for name in batch) for batch in split)
    return [*(f"Batch: {', '.join(batch)}" for batch in split), f"Heaviest: {heaviest}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, items, batch_count, expected_lines):
    """Right when the answer is `No split` exactly where EXPECTED is, or splits every item into ``batch_count``
    non-empty batches whose heaviest load is EXPECTED's and is the one reported."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    if expected_lines == ["No split"] or lines == ["No split"]:
        if lines != expected_lines:
            return {"correct": False, "reason": f"the answer is {lines}, expected {expected_lines}"}
        return {"correct": True, "reason": "no split exists"}
    weights = dict(items)
    batches = [line[len("Batch:"):].strip() for line in lines if line.startswith("Batch:")]
    batches = [[name.strip() for name in batch.split(",")] for batch in batches]
    reported = [line for line in lines if line.startswith("Heaviest:")]
    if len(batches) + len(reported) != len(lines) or len(reported) != 1:
        return {"correct": False, "reason": f"the answer is not Batch lines and one Heaviest line: {lines}"}
    if len(batches) != batch_count:
        return {"correct": False, "reason": f"{len(batches)} batches, expected {batch_count}"}
    flat = [name for batch in batches for name in batch]
    for name in flat:
        if name not in weights:
            return {"correct": False, "reason": f"{name!r} is not one of the items"}
    if sorted(flat) != sorted(weights):
        missing = sorted(set(weights) - set(flat))
        twice = sorted({name for name in flat if flat.count(name) > 1})
        return {"correct": False, "reason": f"items missing {missing}, repeated {twice}"}
    heaviest = max(sum(weights[name] for name in batch) for batch in batches)
    want = expected_lines[-1]
    if f"Heaviest: {heaviest}" != want:
        return {"correct": False, "reason": f"the split's heaviest batch is {heaviest}, the least possible is "
                                            f"{want.split()[1]}"}
    if reported[0] != want:
        return {"correct": False, "reason": f"reported {reported[0]!r}, expected {want!r}"}
    return {"correct": True, "reason": f"a split whose heaviest batch is {heaviest}, the least possible"}
