"""Use case 001 of ce52-subtitle-timeline-repairer: is fixed.srt right, and does the reply list the dropped cues?

fixed.srt is parsed strictly (a BOM, CRLF line ends and extra blank lines between cues ignored): cues numbered 1, 2, 3, ...
in order, each with "HH:MM:SS,mmm --> HH:MM:SS,mmm" and its text; it must equal EXPECTED["cues"] ([start_ms, end_ms, text]).
The last "Dropped: ..." line of the final reply (bullets, bold, backticks and letter case optional) must list
EXPECTED["dropped"], the original cue numbers in order, or say "none" when that list is empty.
"""

import json
import re
from pathlib import Path

EXPECTED = {
    "cues": [
        [
            2300,
            4400,
            "Where were you last night?"
        ],
        [
            4600,
            6700,
            "I told you, I was at the studio."
        ],
        [
            6800,
            8900,
            "Until three in the morning?"
        ],
        [
            9100,
            9200,
            "Yes."
        ],
        [
            10500,
            14000,
            "Then why did Marco call here looking for you?"
        ],
        [
            14100,
            16500,
            "Marco calls everyone."
        ],
        [
            17700,
            21300,
            "Not at two a.m., he doesn't."
        ],
        [
            29000,
            30000,
            "[door slams]"
        ]
    ],
    "dropped": []
}


def check(run):
    path = Path(run) / "workspace" / "fixed.srt"
    if not path.is_file():
        return {"correct": False, "reason": "fixed.srt was not written"}
    text = path.read_text(encoding="utf-8").lstrip("\ufeff").replace("\r\n", "\n")
    blocks = [block for block in re.split(r"\n[ \t]*\n", text.strip()) if block.strip()]
    cues = []
    for number, block in enumerate(blocks, 1):
        lines = [line.rstrip() for line in block.strip().split("\n")]
        if len(lines) < 3 or lines[0].strip() != str(number):
            return {"correct": False, "reason": f"cue {number} of fixed.srt is not numbered {number} or has no text: {block!r}"}
        match = re.fullmatch(r"\s*(\d\d):(\d\d):(\d\d),(\d\d\d) --> (\d\d):(\d\d):(\d\d),(\d\d\d)\s*", lines[1])
        if not match:
            return {"correct": False, "reason": f"cue {number} of fixed.srt has a bad time line: {lines[1]!r}"}
        h1, m1, s1, ms1, h2, m2, s2, ms2 = (int(value) for value in match.groups())
        cues.append([((h1 * 60 + m1) * 60 + s1) * 1000 + ms1, ((h2 * 60 + m2) * 60 + s2) * 1000 + ms2, "\n".join(lines[2:])])
    if cues != EXPECTED["cues"]:
        return {"correct": False, "reason": f"fixed.srt holds {cues}, expected {EXPECTED['cues']}"}
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    if not replies:
        return {"correct": False, "reason": "the agent never replied"}
    stated = None
    for line in replies[-1].splitlines():
        match = re.fullmatch(r"[\s*\-•>]*dropped[\s*]*:[\s*`]*(.*?)[\s*`.]*", line, re.IGNORECASE)
        if match:
            stated = match.group(1).strip()
    if stated is None:
        return {"correct": False, "reason": "the reply has no \"Dropped: ...\" line"}
    if stated.lower() == "none":
        dropped = []
    elif re.fullmatch(r"\d+(\s*,\s*\d+)*", stated):
        dropped = [value.strip() for value in stated.split(",")]
    else:
        return {"correct": False, "reason": f"the Dropped line is not a list of cue numbers or none: {stated!r}"}
    if dropped != EXPECTED["dropped"]:
        return {"correct": False, "reason": f"the reply drops {dropped or 'none'}, expected {EXPECTED['dropped'] or 'none'}"}
    return {"correct": True, "reason": f"fixed.srt has the {len(cues)} expected cues and the dropped cues are right"}
