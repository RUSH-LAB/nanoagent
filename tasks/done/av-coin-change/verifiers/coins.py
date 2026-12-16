"""What every av-coin-change verifier checks: the final reply's last <answer> block holds "Possible: yes", then
"Pieces: N" with N the fewest pieces that make the amount exactly, then one "size: count" line per size used,
largest size first, the counts adding up to N and the sizes to the amount; or only "Possible: no" when no mix of
the sizes makes it, as SKILL.md states. fewest is the student's solver (submissions/av-coin-change/verifier/change.py);
one_way finds one of the fewest mixes from it, and any mix of that many pieces is right."""

import json
import re
from pathlib import Path


def fewest(coins, amount):
    """The fewest coins that make the amount, by dynamic programming over 0..amount; None if impossible."""
    best = [0] + [None] * amount
    for value in range(1, amount + 1):
        options = [best[value - coin] for coin in coins if coin <= value and best[value - coin] is not None]
        best[value] = min(options) + 1 if options else None
    return best[amount]


def greedy(coins, amount):
    """What always taking the largest size that still fits gives: (the pieces, what is left over)."""
    taken, left = [], amount
    for coin in sorted(coins, reverse=True):
        count, left = divmod(left, coin)
        taken += [coin] * count
    return taken, left


def one_way(sizes, amount):
    """One mix of the fewest pieces that makes the amount, as {size: count}; None if none does."""
    if fewest(sizes, amount) is None:
        return None
    mix, left = {}, amount
    while left:
        need = fewest(sizes, left)
        size = max(size for size in sizes if size <= left and fewest(sizes, left - size) == need - 1)
        mix[size] = mix.get(size, 0) + 1
        left -= size
    return mix


def answer(sizes, amount):
    """EXPECTED: the answer's lines for one of the fewest mixes, or ["Possible: no"]."""
    mix = one_way(sizes, amount)
    if mix is None:
        return ["Possible: no"]
    return ["Possible: yes", f"Pieces: {sum(mix.values())}"] + [f"{size}: {mix[size]}" for size in sorted(mix, reverse=True)]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def wrong(reason):
    return {"correct": False, "reason": reason}


def check_answer(run, sizes, amount):
    """Whether the answer is "Possible: no" when nothing makes the amount, or else a mix of the fewest pieces."""
    lines = answer_lines(run)
    if lines is None:
        return wrong("the final reply has no <answer> ... </answer> block")
    best = fewest(sizes, amount)
    if best is None:
        if lines == ["Possible: no"]:
            return {"correct": True, "reason": f"no mix of {sizes} makes {amount}, and the answer says so"}
        return wrong(f"no mix of {sizes} makes {amount}, so the answer is only 'Possible: no', not {lines!r}")
    if lines[0] != "Possible: yes":
        return wrong(f"the first line is {lines[0]!r}, not 'Possible: yes'")
    found = re.fullmatch(r"Pieces: (\d+)", lines[1]) if len(lines) > 1 else None
    if not found:
        return wrong(f"the second line is not 'Pieces: N': {lines[1:2]!r}")
    if int(found[1]) != best:
        return wrong(f"the answer says 'Pieces: {found[1]}', but the fewest is {best}")
    mix = []
    for line in lines[2:]:
        found = re.fullmatch(r"(\d+): (\d+)", line)
        if not found:
            return wrong(f"the line {line!r} is not 'size: count'")
        size, count = int(found[1]), int(found[2])
        if size not in sizes:
            return wrong(f"the line {line!r} names {size}, which is not one of the sizes {sizes}")
        if count < 1:
            return wrong(f"the line {line!r} lists a size it does not use")
        mix.append((size, count))
    sizes_given = [size for size, _ in mix]
    if sizes_given != sorted(set(sizes_given), reverse=True):
        return wrong(f"the sizes {sizes_given} are not each once, largest first")
    pieces = sum(count for _, count in mix)
    if pieces != best:
        return wrong(f"the counts {', '.join(lines[2:])} add up to {pieces} pieces, not {best}")
    total = sum(size * count for size, count in mix)
    if total != amount:
        return wrong(f"{', '.join(lines[2:])} make {total}, not {amount}")
    return {"correct": True, "reason": f"{best} pieces, the fewest that make {amount} exactly"}
