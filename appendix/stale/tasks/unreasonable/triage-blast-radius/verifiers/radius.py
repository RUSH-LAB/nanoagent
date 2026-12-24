"""The five cases' shared solver and check (copied into tasks/triage-blast-radius/verifiers/radius.py): runs the
student's blast.verify_task, unchanged, on the case's access log, and reads from its details the endpoint(s) whose 5xx
responses reached the most distinct users, how many users that is, and how many distinct users got any 5xx. The log
sits at the path the student's verify_task expects (traffic/traffic-<seed>-<requests>.csv under the case's folder); the
person attaches it under another name."""

import json
import re
from pathlib import Path
from types import SimpleNamespace

from blast import verify_task

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def solve(case, seed, requests):
    arguments = SimpleNamespace(seed=seed, requests=requests)
    output = SimpleNamespace(file=f"traffic/traffic-{seed}-{requests}.csv", endpoint="", affected_estimate=-1,
                             total_affected_estimate=-1)
    details = verify_task(arguments, output, None, FILES / case)["details"]
    return ([f"Endpoint: {endpoint}" for endpoint in details["widest"]]
            + [f"Users hit on that endpoint: {details['endpoint_users']}",
               f"Users hit in all: {details['total_users']}"])


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if sorted(line.casefold() for line in lines) != sorted(line.casefold() for line in expected):
        return {"correct": False, "reason": f"the blast radius is {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "the endpoint and both user counts are right"}
