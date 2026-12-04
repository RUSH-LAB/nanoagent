"""Use case 001 of sportsbrief-changes: does the reply end with the right brief, in order?

The reply's closing block is read from the end: entry lines ("Final ...", "Postponed ...", "Rescheduled ...",
"Player ...", or "Nothing new"; bullets, bold, backticks and letter case aside), with blank lines, code fences and
heading lines between them skipped. It must equal EXPECTED line for line.
"""

import json
import re
from pathlib import Path

EXPECTED = ['Final g28: Prairie Bison 98, Harbor Lynx 95',
 'Final g29: Harbor Lynx 103, Lakeside Cranes 97',
 'Final g30: Bayou Herons 95, Delta Otters 90',
 'Final g27: Delta Otters 100, Lakeside Cranes 94',
 'Final g33: Bayou Herons 102, Harbor Lynx 98',
 'Final g34: Delta Otters 94, Prairie Bison 90',
 'Postponed g35: Summit Foxes vs Delta Otters',
 'Player Mara Okafor (Harbor Lynx): available',
 'Player Rosa Quintero (Delta Otters): available']


def check(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    entry = re.compile(
        r"final g\d+: .+ \d+, .+ \d+"
        r"|postponed g\d+: .+ vs\.? .+"
        r"|rescheduled g\d+: .+ vs\.? .+, now \d{4}-\d{2}-\d{2}"
        r"|player .+ \(.+\): (out|questionable|probable|available)"
        r"|nothing new"
    )
    block = []
    for line in reversed(replies[-1].splitlines()):
        text = " ".join(re.sub(r"^[\s>*\-•\d.)]*(?=[A-Za-z])", "", line).replace("*", "").replace("`", "").split())
        text = text.rstrip(".").lower()
        if entry.fullmatch(text):
            block.append(text)
        elif not text or line.strip().startswith(("```", "#")) or text.endswith(":"):
            continue
        else:
            break
    block.reverse()
    wanted = [line.lower() for line in EXPECTED]
    if block != wanted:
        return {"correct": False, "reason": f"the reply ends with {block}, not {wanted}"}
    return {"correct": True, "reason": "the brief is right"}
