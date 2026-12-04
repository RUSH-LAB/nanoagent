"""What every idi-flight-policy verifier checks: the reply ends with "Decision: BOOK|HOLD|REFUSE" and, unless
refused, then "Offer: <offer id>", as SKILL.md states."""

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


def check_decision(run, expected):
    """Whether the reply ends with expected["decision"] and, unless refused, expected["offer"]."""
    lines = reply_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the agent never replied"}
    wanted = [f"Decision: {expected['decision']}"] + ([f"Offer: {expected['offer']}"] if expected["offer"] else [])
    got = lines[-len(wanted):]
    if got != wanted:
        return {"correct": False, "reason": f"the reply ends with {got}, not {wanted}"}
    return {"correct": True, "reason": " ".join(wanted)}
