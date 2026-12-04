"""Use case 001 of energy-corporate-flight-booking: does the reply end with the right booking or refusal?

The last "Booked: <offer id>" or "Refused: <reason>" line of the final reply counts (bullets, bold and
letter case of the label optional). A booking is right when its offer is one of EXPECTED["booked"] (the
offers tied for the lowest qualifying fare); a refusal when its reason is EXPECTED["refused"].
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "booked": [
        "20270112-20270115-04"
    ],
    "refused": ""
}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    decision = None
    for line in replies[-1].splitlines():
        match = re.fullmatch(r"[\s*\-•>]*(booked|refused)[\s*]*:[\s*`]*([A-Za-z0-9_-]+)[\s*`.]*", line, re.IGNORECASE)
        if match:
            decision = (match.group(1).lower(), match.group(2))
    if decision is None:
        return {"correct": False, "reason": "the reply has no \"Booked: ...\" or \"Refused: ...\" line"}
    kind, value = decision
    if EXPECTED["refused"]:
        if kind == "refused" and value == EXPECTED["refused"]:
            return {"correct": True, "reason": f"the visit is refused with {value}"}
        return {"correct": False, "reason": f"the reply says {kind} {value}, not refused {EXPECTED['refused']}"}
    if kind == "booked" and value in EXPECTED["booked"]:
        return {"correct": True, "reason": f"offer {value} is booked"}
    return {"correct": False, "reason": f"the reply says {kind} {value}, not booked {' or '.join(EXPECTED['booked'])}"}
