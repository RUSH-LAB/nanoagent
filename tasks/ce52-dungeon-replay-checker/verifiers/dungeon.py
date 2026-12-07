"""What every ce52-dungeon-replay-checker verifier checks: the final reply's last <answer> block holds the replay's end
state, "Position: X Y", "Keys: N", "Coins: N", "Escaped: yes|no" and "Rejected: ..." (the move numbers the game must
refuse, or "none"), as SKILL.md states. expected is the student's solver
(submissions/ce52-dungeon-replay-checker/verifier/checks.py); level and replay read the case's level file and replay
log."""

import json
import re
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases"


def expected(task, grid):
    # Immutable original tile map plus sets of consumed/opened positions.
    # Never imports production tools, test solver or a precomputed answer.
    tiles = {(x, y): c for y, row in enumerate(grid) for x, c in enumerate(row)}
    position = next(p for p, c in tiles.items() if c == "S")
    picked_keys = set()
    picked_coins = set()
    opened = set()
    invalid = []
    escaped = False
    delta = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0), "W": (0, 0)}
    for index, action in enumerate(task["actions"]):
        dx, dy = delta[action]
        target = (position[0] + dx, position[1] + dy)
        tile = tiles.get(target, "#")
        blocked = escaped or tile == "#" or (tile == "D" and target not in opened and len(picked_keys) == len(opened))
        if blocked:
            invalid.append(index)
            continue
        position = target
        if tile == "K":
            picked_keys.add(target)
        elif tile == "C":
            picked_coins.add(target)
        elif tile == "D":
            opened.add(target)
        elif tile == "E":
            escaped = True
    consumed = picked_keys | picked_coins | opened
    final = [
        "".join("." if c == "S" or (x, y) in consumed else c for x, c in enumerate(row)) for y, row in enumerate(grid)
    ]
    return {
        "x": position[0],
        "y": position[1],
        "keys": len(picked_keys) - len(opened),
        "coins": len(picked_coins),
        "escaped": escaped,
        "grid": final,
        "invalid_actions": invalid,
    }


def level(path):
    """The level file's map rows, top to bottom."""
    return [line for line in Path(path).read_text(encoding="utf-8").splitlines() if line]


def replay(path):
    """The replay log's moves in order, each one of U, D, L, R and W; its numbers count from 1, one per line."""
    moves = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            number, move = line.split()
            assert int(number) == len(moves) + 1, line
            moves.append(move)
    return moves


def answer(level_file, replay_file):
    """EXPECTED: the end state's lines, rejected moves by their number in the log."""
    state = expected({"actions": replay(replay_file)}, level(level_file))
    rejected = ", ".join(str(index + 1) for index in state["invalid_actions"]) or "none"
    return [
        f"Position: {state['x']} {state['y']}",
        f"Keys: {state['keys']}",
        f"Coins: {state['coins']}",
        f"Escaped: {'yes' if state['escaped'] else 'no'}",
        f"Rejected: {rejected}",
    ]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, level_file, replay_file):
    """Whether the answer's five lines are exactly the end state."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    want = answer(level_file, replay_file)
    got = [re.sub(r"\s*,\s*", ", ", " ".join(line.split())) for line in lines]
    for have, need in zip(got, want):
        if have != need:
            return {"correct": False, "reason": f"the answer says {have!r} where it should say {need!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not the {len(want)}: {want!r}"}
    return {"correct": True, "reason": "the end state and the rejected moves are right"}
