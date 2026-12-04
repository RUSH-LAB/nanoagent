"""Use case 003 of sportsbrief-dedup: does the reply end with the redundant reports and the kept ones?

Every "rNN: duplicate of rMM (P%)" line is read (bullets, bold and backticks aside, the last line for a report
counting), and the last "Kept: ..." line. The redundant reports must be EXPECTED's, in its order, each with its
partner and the same percentage as a number; the kept ids must match in order.
"""

import json
import re
from decimal import Decimal
from pathlib import Path

EXPECTED = {'redundant': [['r02', 'r01', 71.1111],
               ['r03', 'r01', 42.5925],
               ['r05', 'r04', 100.0],
               ['r08', 'r07', 100.0]],
 'kept': ['r01', 'r04', 'r06', 'r07', 'r09', 'r10']}


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    redundant, kept = {}, None
    for line in replies[-1].splitlines():
        text = " ".join(line.replace("*", "").replace("`", "").split()).lower()
        text = re.sub(r"^[>\-•\s]*", "", text).rstrip(".")
        match = re.fullmatch(r"(r\d+): duplicate of (r\d+) \((\d+(?:\.\d+)?) ?%\)", text)
        if match:
            redundant.pop(match.group(1), None)
            redundant[match.group(1)] = [match.group(2), Decimal(match.group(3))]
            continue
        match = re.fullmatch(r"kept: (.*)", text)
        if match:
            kept = [part.strip() for part in match.group(1).split(",") if part.strip()]
    stated = [[report, *partner] for report, partner in redundant.items()]
    wanted = [[report, partner, Decimal(str(percent))] for report, partner, percent in EXPECTED["redundant"]]
    if stated != wanted:
        return {"correct": False, "reason": f"the reply's redundant reports are {stated}, not {wanted}"}
    if kept != EXPECTED["kept"]:
        return {"correct": False, "reason": f"the reply keeps {kept}, not {EXPECTED['kept']}"}
    return {"correct": True, "reason": "the redundant and kept reports are right"}
