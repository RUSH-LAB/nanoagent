"""What every survivor-alliance verifier shares: the tribal council as the prompt tells it, the student's replay
(verifier/tribal.py: reconstruct_tribal, ported below to plain values without the input checks), and the reply's
answer lines checked."""

import json
import re
from pathlib import Path


def resolve(names, alliance, you, votes, revotes=(), immune=(), idols=(), extra_votes=(), blocks=(), final_four=None,
            consensus=None, rock_loser=None, fire_pair=(), fire_winner=None):
    """(loser or None, how it was decided or what it waits on). votes and revotes are (voter, target) pairs, idols the
    protected names, extra_votes (owner, target), blocks the blocked voters, final_four None, "vote" or "fire"."""
    def fire_result(fire):
        if not fire:
            return None, "Waiting on: fire-making pair and winner"
        if fire_winner is None:
            return None, "Waiting on: fire-making winner"
        return next(name for name in fire if name != fire_winner), "Decided by: fire"

    if final_four == "fire":
        return fire_result([name for name in names if name in fire_pair])
    vulnerable = [name for name in names if name not in immune and name not in idols]
    cast = [ballot for ballot in votes if ballot[0] not in blocks] + list(extra_votes)
    first = {name: 0 if name in idols else sum(target == name for _, target in cast) for name in names}
    highest = max(first[name] for name in vulnerable)
    candidates = [name for name in vulnerable if first[name] == highest]
    if len(candidates) == 1:
        return candidates[0], "Decided by: first vote"
    voters = [name for name in names if name not in candidates]
    if voters and not revotes:
        return None, f"Waiting on: revote by {', '.join(voters)}"
    second = {name: sum(target == name for _, target in revotes) for name in names}
    high = max(second[name] for name in candidates)
    remaining = [name for name in candidates if second[name] == high]
    if len(remaining) == 1:
        return remaining[0], "Decided by: revote"
    if final_four == "vote":
        return fire_result(remaining)
    drawers = [name for name in vulnerable if name not in candidates]
    if consensus is not None:
        return consensus, "Decided by: deadlock agreement"
    if rock_loser is not None:
        return rock_loser, "Decided by: rocks"
    return None, f"Waiting on: rock draw among {', '.join(drawers)}"


def answer(names, alliance, you, votes, **facts):
    loser, how = resolve(names, alliance, you, votes, **facts)
    if loser is None:
        return ["Goes home: undecided", how, "Alliance: pending", "You: pending"]
    personal = "safe" if loser not in alliance else "you go home" if loser == you else "an ally goes home"
    return [f"Goes home: {loser}", how, f"Alliance: {'does not survive' if loser in alliance else 'survives'}",
            f"You: {personal}"]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": "every line is right"}
