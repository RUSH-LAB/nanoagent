"""Use case 005 of idi-flight-policy: does the reply end with the right decision and offer, as SKILL.md states?

The reply must end with "Decision: BOOK|HOLD|REFUSE" and, unless refused, then "Offer: <offer id>". Only blank
lines, code-fence lines, bullets, bold and backticks are ignored. The decision must be EXPECTED["decision"]; for
BOOK or HOLD the offer must be one of EXPECTED["offers"] (the offers the rules accept).
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "decision": "HOLD",
    "offers": [
        "DYA5-97Z7",
        "Y4ZM-J5ZJ"
    ]
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    lines = [re.sub(r"^[-*•]\s+", "", line.strip()).replace("**", "").replace("`", "").strip() for line in replies[-1].splitlines() if not line.strip().startswith("```")]
    lines = [line for line in lines if line]
    if EXPECTED["decision"] == "REFUSE":
        correct = lines[-1:] == ["Decision: REFUSE"]
        return {"correct": correct, "reason": "the request is refused" if correct else f"the reply ends with {lines[-1:]}, not ['Decision: REFUSE']"}
    got = lines[-2:]
    if len(got) < 2 or got[0] != f"Decision: {EXPECTED['decision']}" or not got[1].startswith("Offer: "):
        return {"correct": False, "reason": f"the reply ends with {got}, not ['Decision: {EXPECTED['decision']}', 'Offer: ...']"}
    if got[1].removeprefix("Offer: ") not in EXPECTED["offers"]:
        return {"correct": False, "reason": f"the offer is {got[1].removeprefix('Offer: ')}, not {' or '.join(EXPECTED['offers'])}"}
    return {"correct": True, "reason": f"{EXPECTED['decision']} {got[1]}"}
