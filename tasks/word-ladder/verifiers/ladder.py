"""What every word-ladder verifier checks: the final reply's last <answer> block is a shortest ladder from the start
word to the end word, one word per line, every word in the dictionary (the skill's dictionary.json, the student's
ENABLE four-letter words), each changing one letter of the one before and none
repeated; or "No ladder" when none exists, as SKILL.md states. Any shortest ladder passes, as in the student's check
(submissions/word-ladder/verifier/ladder.py)."""

import json
import re
from collections import deque
from pathlib import Path

WORDS = frozenset(json.loads((Path(__file__).resolve().parent.parent / "skill/solve-ladder/dictionary.json").read_text(encoding="utf-8")))


def shortest(start, end):
    """One shortest ladder by breadth-first search, neighbours in alphabetical order; None if there is none, as when
    either end is not in the dictionary."""
    if start not in WORDS or end not in WORDS:
        return None
    before = {start: None}
    queue = deque([start])
    while queue:
        word = queue.popleft()
        if word == end:
            break
        for index in range(4):
            for letter in "abcdefghijklmnopqrstuvwxyz":
                step = word[:index] + letter + word[index + 1:]
                if step in WORDS and step not in before:
                    before[step] = word
                    queue.append(step)
    if end not in before:
        return None
    path = [end]
    while before[path[-1]]:
        path.append(before[path[-1]])
    return path[::-1]


def answer(start, end):
    """Compute one shortest ladder from the skill's dictionary."""
    return shortest(start, end) or ["No ladder"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, expected):
    """Whether the answer is a valid ladder as short as EXPECTED's between its ends, or "No ladder" when EXPECTED is."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if not lines:
        return {"correct": False, "reason": "the final answer block is empty"}
    got = [line.casefold() for line in lines]
    if expected == ["No ladder"] or got == ["no ladder"]:
        if got != [line.casefold() for line in expected]:
            return {"correct": False, "reason": f"the answer is {lines!r}, not {expected!r}"}
        return {"correct": True, "reason": "the answer says rightly that no ladder exists"}
    if got[0] != expected[0] or got[-1] != expected[-1]:
        return {"correct": False, "reason": f"the ladder {got!r} should run from {expected[0]} to {expected[-1]}"}
    for word in got:
        if word not in WORDS:
            return {"correct": False, "reason": f"{word} is not in the dictionary"}
    for before, after in zip(got, got[1:]):
        if len(before) != 4 or len(after) != 4 or sum(a != b for a, b in zip(before, after)) != 1:
            return {"correct": False, "reason": f"{before} to {after} does not change exactly one letter"}
    if len(set(got)) != len(got):
        return {"correct": False, "reason": f"the ladder {got!r} repeats a word"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the ladder {got!r} has {len(got)} words; a shortest has {len(expected)}"}
    return {"correct": True, "reason": f"{got!r} is a shortest ladder"}
