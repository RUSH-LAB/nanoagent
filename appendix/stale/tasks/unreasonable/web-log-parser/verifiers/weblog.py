"""What every web-log-parser verifier shares: the case's nginx error.log read line by line with the student's parser
and classifier (src/plugin/log.py: ERROR_RE and categorize_error, copied below unchanged), the entries in the time
window the prompt gives counted per category, and the reply's lines checked."""

import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"

ERROR_RE = re.compile(
    r'^(?P<timestamp>\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2}) '
    r'\[(?P<level>\w+)\] (?P<pid>\d+)#\d+: '
    r'(?:\*(?P<connection>\d+) )?(?P<message>.+)$'
)


def categorize_error(message: str) -> str:
    """Map an Nginx error message to a semantic category.

    Order matters: a message like "Connection refused while connecting to upstream"
    matches both connection_refused and upstream_error, and connection_refused wins.
    """
    lowered = message.lower()
    if "connection refused" in lowered:
        return "connection_refused"
    if "permission denied" in lowered:
        return "permission_denied"
    if "no such file or directory" in lowered:
        return "file_not_found"
    if "timed out" in lowered or "timeout" in lowered:
        return "timeout"
    if "upstream" in lowered:
        return "upstream_error"
    return "unknown"


LABELS = {"connection_refused": "connection refused", "permission_denied": "permission denied",
          "file_not_found": "file not found", "timeout": "timeout", "upstream_error": "upstream error",
          "unknown": "unknown"}


def answer(case, name, since=None, until=None):
    """The count per category of the log's entries with since <= timestamp < until (YYYY/MM/DD HH:MM:SS, None for
    no bound), in the classifier's order; a line not in the error-log format is no entry."""
    counts = dict.fromkeys(LABELS, 0)
    for line in (FILES / case / name).read_text(encoding="utf-8").splitlines():
        match = ERROR_RE.match(line)
        if not match:
            continue
        stamp = match["timestamp"]
        if (since is None or stamp >= since) and (until is None or stamp < until):
            counts[categorize_error(match["message"])] += 1
    return [f"{LABELS[key]}: {count}" for key, count in counts.items()]


def check_answer(run, expected):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not found:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    got = [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()]
    for index, want in enumerate(expected):
        if index >= len(got):
            return {"correct": False, "reason": f"the answer stops before {want!r}"}
        if got[index] != want:
            return {"correct": False, "reason": f"the answer has {got[index]!r} where {want!r} belongs"}
    if len(got) > len(expected):
        return {"correct": False, "reason": f"the answer has extra lines: {got[len(expected):]}"}
    return {"correct": True, "reason": "every line is right"}
