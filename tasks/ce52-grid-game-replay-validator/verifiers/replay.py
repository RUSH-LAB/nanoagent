"""What every ce52-grid-game-replay-validator verifier shares: the case's level file and input recording read into
the student's replay oracle (checks.expected), its result written in SKILL.md's answer lines, and the reply's
answer block compared with them."""

import json
import re
from pathlib import Path

from checks import expected

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
MOVES = {"UP": "U", "DOWN": "D", "LEFT": "L", "RIGHT": "R", "WAIT": "W"}


def level(case, name):
    return (FILES / case / name).read_text(encoding="utf-8").splitlines()


def recording(case, name):
    """(frame, action letter) per input line of the recording, in order; comment and blank lines skipped."""
    inputs = []
    for line in (FILES / case / name).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        frame, word = line.split()
        inputs.append((int(frame), MOVES[word]))
    return inputs


def answer(case, level_name, recording_name):
    """The answer's lines for the level and recording, from the student's oracle."""
    inputs = recording(case, recording_name)
    state = expected({"actions": [action for _, action in inputs]}, level(case, level_name))
    rejected = [str(inputs[index][0]) for index in state["invalid_actions"]]
    return [
        f"Position: {state['x']} {state['y']}",
        f"Keys: {state['keys']}",
        f"Coins: {state['coins']}",
        f"Escaped: {'yes' if state['escaped'] else 'no'}",
        f"Rejected: {', '.join(rejected) if rejected else 'none'}",
        "Map:",
        *state["grid"],
    ]


def check_answer(run, want):
    """Whether the last answer block holds exactly the expected lines (spaces inside a line not counted)."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for number, (line, right) in enumerate(zip(got, want), 1):
        if line != right:
            return {"correct": False, "reason": f"answer line {number} is {line!r}, not {right!r}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(want)}"}
    return {"correct": True, "reason": "every answer line is right"}
