"""What every tonylexfi-vintage-guard verifier checks: the final reply's last <answer> block lists, for each requested
series and month, the release that was current at the cutoff, one "<series> <period> <release id> <value>" line
each, sorted by series then period, as SKILL.md states. The rule is the student's
(submissions/tonylexfi-vintage-guard/verifier/rules.py, expected): a release counts when it was published at or
before the cutoff and its period is not after the cutoff's month; of those, the greatest (published, revision,
release id) wins, the id compared as text."""

import csv
import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def releases(case):
    with open(FILES / case / "release_log.csv", newline="", encoding="utf-8") as handle:
        return [{**row, "value": int(row["value"]), "revision": int(row["revision"])} for row in csv.DictReader(handle)]


def current(rows, cutoff, series):
    """The student's expected(): {(series, period): release} for the cutoff, an ISO UTC stamp."""
    groups = {}
    for row in rows:
        if row["series"] not in series or row["published_utc"] > cutoff or row["period"] > cutoff[:7]:
            continue
        key = (row["series"], row["period"])
        old = groups.get(key)
        if old is None or (row["published_utc"], row["revision"], row["release_id"]) > (
            old["published_utc"], old["revision"], old["release_id"]
        ):
            groups[key] = row
    return dict(sorted(groups.items()))


def answer(case, cutoff, series):
    """EXPECTED: one "<series> <period> <release id> <value>" line per series and month, or "none"."""
    found = current(releases(case), cutoff, series)
    return [f"{s} {p} {row['release_id']} {row['value']}" for (s, p), row in found.items()] or ["none"]


def answer_lines(run):
    """The nonblank lines of the last <answer> ... </answer> block of the final reply, stripped; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_answer(run, expected):
    """Whether the answer's lines are exactly the current releases, in order."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in lines]
    if got != expected:
        return {"correct": False, "reason": f"the answer is {got!r}, not {expected!r}"}
    return {"correct": True, "reason": f"the answer is exactly {expected!r}"}
