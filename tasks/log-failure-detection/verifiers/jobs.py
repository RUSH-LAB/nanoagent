"""What every log-failure-detection verifier shares: the jobs the prompt names and the case's scheduler.log read
into the student's jobs and events, the student's replay (verifier/rules.py, copied below with its KINDS and FAIL) for each job's final
status, and the reply's lines checked."""

import json
import re
from dataclasses import dataclass
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
KINDS = {'QUEUED': 'queued', 'START': 'running', 'ERROR': 'failed', 'SUCCESS': 'succeeded'}
FAIL = {'running', 'failed', 'missing'}


@dataclass
class Event:
    job_id: str
    timestamp: str
    sequence: int
    event: str


def replay(jobs, events):
    if len(set(jobs)) != len(jobs) or any(not isinstance(job, str) or not job for job in jobs):
        return None
    sequence = set()
    grouped = {job: [] for job in jobs}
    for e in events:
        if e.job_id not in grouped or e.event not in KINDS or type(e.sequence) is not int or e.sequence in sequence:
            return None
        if not isinstance(e.timestamp, str) or len(e.timestamp) != 20 or not e.timestamp.endswith('Z'):
            return None
        sequence.add(e.sequence)
        grouped[e.job_id].append(e)
    return {job: (KINDS[sorted(grouped[job], key=lambda e: (e.timestamp, e.sequence))[-1].event] if grouped[job] else 'missing') for job in jobs}


def read(case):
    """The events of the case's scheduler.log, whose lines read `<timestamp> seq=<n> job=<id> <EVENT>` (other lines,
    such as worker notes, carry no event)."""
    events = []
    for line in (FILES / case / "scheduler.log").read_text(encoding="utf-8").splitlines():
        found = re.fullmatch(r"(\S+Z) seq=(\d+) job=(\S+) (QUEUED|START|ERROR|SUCCESS)", line.strip())
        if found:
            stamp, seq, job, kind = found.groups()
            events.append(Event(job, stamp, int(seq), kind))
    return events


def answer(case, jobs):
    """The answer lines for the jobs the prompt names, in its order. The log also holds other jobs' events, which
    the student's replay is not given."""
    events = [e for e in read(case) if e.job_id in jobs]
    statuses = replay(jobs, events)
    if statuses is None:
        raise ValueError(f"case {case}: the student's replay rejects the log")
    attention = [job for job in jobs if statuses[job] in FAIL]
    return [f"{job}: {statuses[job]}" for job in jobs] + [f"Needs attention: {', '.join(attention) or 'none'}"]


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
    return {"correct": True, "reason": f"the answer's {len(expected)} lines are right"}
