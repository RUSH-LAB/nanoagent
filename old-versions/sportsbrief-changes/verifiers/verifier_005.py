"""Use case 005 of sportsbrief-changes: does the reply end with the right brief, in order?

The reply's closing block is read from the end: entry lines ("Final ...", "Postponed ...", "Rescheduled ...",
"Player ...", or "Nothing new"; bullets, bold, backticks and letter case aside), with blank lines, code fences and
heading lines between them skipped. It must equal EXPECTED line for line.
"""

import json
import re
from pathlib import Path

EXPECTED = ['Final g41: Ridge Wolves 90, Summit Foxes 88',
 'Final g43: Prairie Bison 97, Delta Otters 93',
 'Final g44: Bayou Herons 110, Ridge Wolves 102',
 'Final g46: Lakeside Cranes 95, Prairie Bison 92',
 'Final g48: Harbor Lynx 99, Ridge Wolves 97',
 'Rescheduled g45: Summit Foxes vs Harbor Lynx, now 2026-11-20',
 'Player Jalen Petrov (Prairie Bison): probable',
 'Player Teo Lindqvist (Summit Foxes): out']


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
