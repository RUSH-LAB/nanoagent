"""What every secret-santa-matcher verifier checks: the final reply's last <answer> block holds a valid assignment,
one "<giver>: <receiver>" line per person, or "Impossible" only when no valid assignment exists, as SKILL.md states.
The rules and the solver are the student's (submissions/secret-santa-matcher/src/plugin/santa.py, problems and
solve)."""

import json
import re
from functools import cache
from pathlib import Path


def allowed_receivers(people, excluded):
    return {g: [r for r in people if r != g and (g, r) not in excluded] for g in people}


def solve(people, excluded, one_loop):
    """One valid assignment as {giver: receiver}, or None when none exists: the student's backtracking solve."""
    allowed = allowed_receivers(people, excluded)
    index = {p: i for i, p in enumerate(people)}
    n, full = len(people), (1 << len(people)) - 1
    if not one_loop:
        @cache
        def count(i, used):
            if i == n:
                return 1
            return sum(count(i + 1, used | 1 << index[r]) for r in allowed[people[i]] if not used >> index[r] & 1)

        if not count(0, 0):
            return None
        pairs, used = {}, 0
        for giver in people:
            receiver = next(r for r in allowed[giver] if not used >> index[r] & 1
                            and count(index[giver] + 1, used | 1 << index[r]))
            pairs[giver], used = receiver, used | 1 << index[receiver]
        return pairs
    first = people[0]

    @cache
    def paths(at, seen):
        if seen == full:
            return 1 if first in allowed[at] else 0
        return sum(paths(r, seen | 1 << index[r]) for r in allowed[at] if not seen >> index[r] & 1)

    if n < 2 or not paths(first, 1 << index[first]):
        return None
    pairs, at, seen = {}, first, 1 << index[first]
    while seen != full:
        receiver = next(r for r in allowed[at] if not seen >> index[r] & 1 and paths(r, seen | 1 << index[r]))
        pairs[at], at, seen = receiver, receiver, seen | 1 << index[receiver]
    pairs[at] = first
    return pairs


def problems(people, excluded, one_loop, pairs):
    """Every rule the (giver, receiver) pairs break: the student's problems, as sentences."""
    known, found = set(people), []
    gives, gets = {p: [] for p in people}, {p: [] for p in people}
    for giver, receiver in pairs:
        for name in (giver, receiver):
            if name not in known:
                found.append(f"{name} is not in the group")
        if giver in known and receiver in known:
            gives[giver].append(receiver)
            gets[receiver].append(giver)
            if giver == receiver:
                found.append(f"{giver} gives to themselves")
            elif (giver, receiver) in excluded:
                found.append(f"{giver} may not give to {receiver}")
    for person in people:
        if len(gives[person]) != 1:
            found.append(f"{person} gives {len(gives[person])} gifts")
        if len(gets[person]) != 1:
            found.append(f"{person} receives {len(gets[person])} gifts")
    if one_loop and not found:
        loop, at = 1, gives[people[0]][0]
        while at != people[0]:
            loop, at = loop + 1, gives[at][0]
        if loop != len(people):
            found.append(f"starting from {people[0]}, the loop returns after {loop} of {len(people)} people")
    return found


def answer(people, excluded, one_loop):
    """EXPECTED: one valid assignment, a "<giver>: <receiver>" line per person in the group's order, or Impossible."""
    pairs = solve(people, set(excluded), one_loop)
    return ["Impossible"] if pairs is None else [f"{giver}: {pairs[giver]}" for giver in people]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, people, excluded, one_loop, expected, aliases=None):
    """Whether the answer is Impossible exactly when expected is, and otherwise an assignment breaking no rule.
    aliases maps another name the message gives a person (such as "Grandma Rosa") to their name in people."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if expected == ["Impossible"]:
        if lines != ["Impossible"]:
            return {"correct": False, "reason": f"no valid assignment exists, so the answer is Impossible, not {lines!r}"}
        return {"correct": True, "reason": "no valid assignment exists, and the answer says Impossible"}
    if lines == ["Impossible"]:
        return {"correct": False, "reason": f"a valid assignment exists, such as {expected!r}"}
    aliases = aliases or {}
    pairs = [tuple(aliases.get(part.strip(), part.strip()) for part in line.split(":", 1)) for line in lines]
    if any(len(pair) != 2 for pair in pairs):
        return {"correct": False, "reason": f"every line must be '<giver>: <receiver>': {lines!r}"}
    found = problems(people, set(excluded), one_loop, pairs)
    if found:
        return {"correct": False, "reason": f"{'; '.join(found)} (a valid assignment is {expected!r})"}
    return {"correct": True, "reason": f"the assignment {lines!r} breaks no rule"}
