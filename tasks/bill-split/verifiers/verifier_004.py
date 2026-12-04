"""Use case 004 of bill-split: does the reply end with each person's share and the total, as SKILL.md states?

The reply must end with one "Name: $12.34" line per person in A to Z order, then "Total: $12.34", names as the
request writes them. Only blank lines, code-fence lines, bullets, bold and backticks are ignored.
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "total": "143.50",
    "shares": {
        "Ana": "67.42",
        "Ben": "57.32",
        "Cleo": "0.00",
        "Dev": "12.22",
        "Ivy": "6.54"
    }
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    lines = [re.sub(r"^[-*•]\s+", "", line.strip()).replace("**", "").replace("`", "").strip() for line in replies[-1].splitlines() if not line.strip().startswith("```")]
    lines = [line for line in lines if line]
    wanted = [f"{name}: ${EXPECTED['shares'][name]}" for name in sorted(EXPECTED["shares"])] + [f"Total: ${EXPECTED['total']}"]
    got = lines[-len(wanted):]
    if got != wanted:
        return {"correct": False, "reason": f"the reply ends with {got}, not {wanted}"}
    return {"correct": True, "reason": "every share and the total are right"}
