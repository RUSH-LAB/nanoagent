"""What every kw118-cache-trace verifier shares: a case's cache and accesses (told in the prompt, or a trace file of
hex addresses) replayed by the student's logic.compute, written in SKILL.md's form, and the check of the final
reply's last <answer> block."""

import json
import re
from pathlib import Path

from contract import ComputeInput, Policy
from logic import compute

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def trace_file(case, name):
    """The addresses of use-cases/files/<case>/<name>: one hex address per line, oldest first."""
    text = (FILES / case / name).read_text(encoding="utf-8")
    return [int(line.strip(), 16) for line in text.splitlines() if line.strip()]


def replay(addresses, sets, ways, block_size, policy):
    """The answer's lines: one per access (hit, miss, or miss and the block evicted), the totals, then each set's
    ways in order."""
    result = compute(ComputeInput(addresses=addresses, sets=sets, ways=ways, block_size=block_size,
                                  policy=Policy(policy)), None)
    lines = [("hit" if hit else "miss" if old == -1 else f"miss, evicts block {old}")
             for hit, old in zip(result.hits, result.evicted)]
    lines += [f"Hits: {result.hit_count}", f"Misses: {result.miss_count}"]
    lines += [f"Set {s}: " + ", ".join("empty" if block == -1 else str(block) for block in ways)
              for s, ways in enumerate(result.lines)]
    return lines


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_trace(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for number, (got, want) in enumerate(zip(lines, expected), 1):
        if got != want:
            return {"correct": False, "reason": f"line {number} is {got!r}, not {want!r}"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "the trace is right"}
