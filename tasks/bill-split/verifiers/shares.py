"""What every bill-split verifier checks: the reply ends with one "Name: $12.34" line per person in A to Z
order, then "Total: $12.34", as SKILL.md states."""

import json
import re
from pathlib import Path


def reply_lines(run):
    """The final reply's nonblank lines, with code-fence lines dropped and bullets, bold and backticks removed; None if the agent never replied."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return None
    lines = [re.sub(r"^[-*•]\s+", "", line.strip()).replace("**", "").replace("`", "").strip() for line in replies[-1].splitlines() if not line.strip().startswith("```")]
    return [line for line in lines if line]


def check_shares(run, expected):
    """Whether the reply ends with expected["shares"] in A to Z order, then expected["total"]."""
    lines = reply_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the agent never replied"}
    wanted = [f"{name}: ${expected['shares'][name]}" for name in sorted(expected["shares"])] + [f"Total: ${expected['total']}"]
    got = lines[-len(wanted):]
    if got != wanted:
        return {"correct": False, "reason": f"the reply ends with {got}, not {wanted}"}
    return {"correct": True, "reason": "every share and the total are right"}
