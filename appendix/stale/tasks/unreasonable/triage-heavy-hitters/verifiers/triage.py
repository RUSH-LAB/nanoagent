"""What every triage-heavy-hitters verifier shares: the case's access log read by the student's checks.read_log, the
student's exact_counts of 5xx responses and of all requests per endpoint (as its find-error-hotspot check does), the
answer's lines, and the check of the final reply."""

import json
import re
from pathlib import Path
from types import SimpleNamespace

from checks import exact_counts, read_log

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
ENDPOINT = SimpleNamespace(value="endpoint")
SERVER_ERROR, ANY = SimpleNamespace(value="5xx"), SimpleNamespace(value="any")


def hotspot_lines(case, percent):
    """'Endpoint: X', 'Endpoint 5xx: N', 'All 5xx: N', 'High traffic: yes|no' for the case's log, high traffic
    meaning at least ``percent`` percent of all requests, the line the person gives."""
    rows = read_log(FILES / case, "access_log.csv")
    if isinstance(rows, str):
        raise ValueError(rows)
    errors, error_total = exact_counts(rows, ENDPOINT, SERVER_ERROR)
    traffic, total = exact_counts(rows, ENDPOINT, ANY)
    most = max(errors.values())
    hotspots = [endpoint for endpoint, count in errors.items() if count == most]
    if len(hotspots) != 1:
        raise ValueError(f"case {case}: {hotspots} tie for the most 5xx responses")
    endpoint = hotspots[0]
    heavy = "yes" if traffic[endpoint] * 100 >= percent * total else "no"
    return [f"Endpoint: {endpoint}", f"Endpoint 5xx: {most}", f"All 5xx: {error_total}", f"High traffic: {heavy}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_hotspot(run, expected_lines):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for i, want in enumerate(expected_lines):
        got = lines[i] if i < len(lines) else "nothing"
        if got != want:
            return {"correct": False, "reason": f"line {i + 1} of the answer is {got} where it should be {want}"}
    if len(lines) > len(expected_lines):
        return {"correct": False, "reason": f"the answer has extra lines {lines[len(expected_lines):]}"}
    return {"correct": True, "reason": "the endpoint, its 5xx count, the total and the traffic share match"}
