"""The five cases' shared solver and check (copied into tasks/rrule-expander/verifiers/occurrences.py): reads a calendar
invite (.ics: the event's DTSTART and RRULE), expands it over the dates the message asks about with the student's
verifier _expand (copied as rrule_rules.py), and checks the final reply's answer."""

import json
import re
from pathlib import Path

from rrule_rules import _expand

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def read_invite(case, name, render):
    """(DTSTART, RRULE) of the invite's event, as the file writes them (lines unfolded); ``render`` gives the file as
    the run does (a relative case's rendered for its date)."""
    text = render((FILES / case / name).read_text(encoding="utf-8")).replace("\r\n ", "").replace("\n ", "")
    start = re.search(r"^DTSTART[^:\n]*:(\S+)$", text, re.M)[1]
    rule = re.search(r"^RRULE:(\S+)$", text, re.M)[1]
    return start, rule


def solve(case, name, first_day, last_day, render=str):
    """Each occurrence from the start of ``first_day`` to the end of ``last_day`` (YYYYMMDD), as ``YYYY-MM-DD HH:MM``,
    in order; ``none`` when there is none. ``render``: a relative case's, rendering its invite for the run's date."""
    start, rule = read_invite(case, name, render)
    found = _expand(start, rule, f"{first_day}T000000", f"{last_day}T235959", 1000)["occurrences"]
    return [f"{t[:4]}-{t[4:6]}-{t[6:8]} {t[9:11]}:{t[11:13]}" for t in found] or ["none"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        return {"correct": False, "reason": f"the occurrences are {expected!r}, not {lines!r}"}
    return {"correct": True, "reason": "every occurrence in the dates asked about, in order"}
