"""Use case 003 of chess-best-move: does the reply end with the mating move?

The last "Move: <uci>" line counts (bullets, bold, backticks and letter case optional); its move must be EXPECTED.
"""

import json
import re
from pathlib import Path

EXPECTED = 'f2f1q'


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    moves = [match.group(1).lower() for line in replies[-1].splitlines() if (match := re.fullmatch(r"[\s>*\-•]*move[\s*`]*:[\s*`]*([a-h][1-8][a-h][1-8][qrbn]?)[\s*`.]*", line, re.IGNORECASE))]
    if not moves:
        return {"correct": False, "reason": "the reply has no line \"Move: <uci>\""}
    correct = moves[-1] == EXPECTED
    return {"correct": correct, "reason": f"the reply's move is {moves[-1]}{'' if correct else f', not {EXPECTED}'}"}
