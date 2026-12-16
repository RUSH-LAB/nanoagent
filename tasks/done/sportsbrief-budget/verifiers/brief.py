"""What every sportsbrief-budget verifier checks: the final reply's last <answer> block holds the best selection's
ids, its tokens and its importance, as SKILL.md states. The rules are the student's
(submissions/sportsbrief-budget/verifier/rules.py, best): a snippet's tokens are its whitespace-separated words; the
most importance within the budget, then the fewest tokens, then the first sorted id list joined by commas, which
for the student's zero-padded ids s01, s02, ... is the item numbers compared one by one."""

import itertools
import json
import re
from pathlib import Path


def answer(snippets, budget):
    """EXPECTED: "Selected: ...", "Tokens: N", "Importance: N" for the (item number, importance, text) snippets."""
    sized = [(i, w, len(t.split())) for i, w, t in snippets]
    fits = [c for k in range(len(sized) + 1) for c in itertools.combinations(sorted(sized), k)
            if sum(size for *_, size in c) <= budget]
    chosen = min(fits, key=lambda c: (-sum(w for _, w, _ in c), sum(s for *_, s in c), [i for i, *_ in c]))
    return [f"Selected: {', '.join(str(i) for i, *_ in chosen) or 'none'}", f"Tokens: {sum(s for *_, s in chosen)}",
            f"Importance: {sum(w for _, w, _ in chosen)}"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, expected):
    """Whether the answer's three lines are exactly the expected ones (spacing aside)."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in lines]
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got!r}, not {expected!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected!r}"}
