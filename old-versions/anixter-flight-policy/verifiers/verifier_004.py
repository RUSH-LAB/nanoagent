"""Use case 004 of anixter-flight-policy: does the reply end with the right decision and offer?

The last "Decision: BOOK|HOLD|REFUSE" line and the last "Offer: <offer id>" line of the final reply count
(bullets, bold, backticks and letter case of the label optional). The decision must be EXPECTED["decision"];
for BOOK or HOLD the offer must be one of EXPECTED["offers"] (the offers the rules accept).
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "decision": "HOLD",
    "offers": [
        "MQPX-BUYD",
        "NBJ4-BLNM"
    ]
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    stated = {}
    for line in replies[-1].splitlines():
        match = re.fullmatch(r"[\s*\-•>]*(decision|offer)[\s*]*:[\s*`]*([A-Za-z0-9_-]+)[\s*`.]*", line, re.IGNORECASE)
        if match:
            stated[match.group(1).lower()] = match.group(2)
    if "decision" not in stated:
        return {"correct": False, "reason": "the reply has no \"Decision: ...\" line"}
    if stated["decision"].upper() != EXPECTED["decision"]:
        return {"correct": False, "reason": f"the decision is {stated['decision']}, not {EXPECTED['decision']}"}
    if EXPECTED["decision"] == "REFUSE":
        return {"correct": True, "reason": "the request is refused"}
    if "offer" not in stated:
        return {"correct": False, "reason": "the reply has no \"Offer: ...\" line"}
    if stated["offer"].upper() not in EXPECTED["offers"]:
        return {"correct": False, "reason": f"the offer is {stated['offer']}, not {' or '.join(EXPECTED['offers'])}"}
    return {"correct": True, "reason": f"{EXPECTED['decision']} offer {stated['offer']}"}
