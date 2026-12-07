"""What every degree-audit-checker verifier shares: a case's unofficial transcript and degree requirements page (both
as the student copied them into text files) made into the student's catalog data, audited by the student's
audit.solve and audit.build_audit, written in SKILL.md's form, and the check of the final reply's last <answer> block."""

import json
import re
from pathlib import Path

import catalog
from audit import build_audit, solve

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
COUNTS = {"one": 1, "two": 2, "three": 3, "four": 4}
HEADER = re.compile(r"^(.+) \((complete all of these|complete (\w+) of these|(\d+) credit hours from these), "
                    r"(C- or better|any passing grade)\)$")
LISTED = re.compile(r"^\s+([A-Z]{4} \d{3}) (.+) \((\d+)\)$")
TAKEN = re.compile(r"^([A-Z]{4} \d{3})\s+(.+?)\s+(\d+)\s+(\S+)$")
TERM = re.compile(r"^(Spring|Fall) \d{4}$")


def read_requirements(path):
    """The program as the student's catalog.PROGRAMS writes one, with each listed course's credits."""
    lines = path.read_text(encoding="utf-8").splitlines()
    total = int(re.search(r"at least (\d+) credit hours", "\n".join(lines)).group(1))
    if total != catalog.TOTAL_CREDITS:
        raise ValueError(f"the page asks for {total} credits; the student's solver knows {catalog.TOTAL_CREDITS}")
    requirements, credits = [], {}
    for line in lines:
        if header := HEADER.match(line):
            title, rule, count, hours, grade = header.groups()
            kind, needed = ("credits", int(hours)) if hours else ("choose", COUNTS[count]) if count else ("all", 0)
            requirements.append({"id": title, "title": title, "kind": kind, "needed": needed,
                                 "min_grade": "C-" if grade == "C- or better" else "D-", "courses": []})
        elif listed := LISTED.match(line):
            requirements[-1]["courses"].append(listed.group(1))
            credits[listed.group(1)] = (listed.group(2), int(listed.group(3)))
    for requirement in requirements:
        if requirement["kind"] == "all":
            requirement["needed"] = len(requirement["courses"])
    return {"name": lines[0].split(":")[0], "requirements": requirements}, credits


def read_transcript(path):
    """The attempts as the student's [term, course, grade] rows, with each course's credits."""
    rows, credits, term = [], {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if TERM.match(line.strip()):
            term = line.strip()
        elif taken := TAKEN.match(line.strip()):
            course, title, hours, grade = taken.groups()
            rows.append([term, course, grade])
            credits[course] = (title, int(hours))
    return rows, credits


def audit(case):
    """The answer's lines for use-cases/files/<case>/: one per requirement, the credits, and whether they can graduate."""
    program, listed = read_requirements(FILES / case / "requirements.txt")
    rows, taken = read_transcript(FILES / case / "transcript.txt")
    catalog.COURSES.clear()
    catalog.COURSES.update({**listed, **taken})
    catalog.PROGRAMS.clear()
    catalog.PROGRAMS["program"] = program
    _, placed = solve("program", rows)
    _, result = build_audit("program", rows, placed)
    lines = []
    for requirement, outcome in zip(program["requirements"], result.requirements):
        unit = "credit" if requirement["kind"] == "credits" else "course"
        left = outcome.missing
        lines.append(f"{requirement['title']}: " + ("complete" if outcome.satisfied else f"missing {left} {unit}{'s' if left > 1 else ''}"))
    return [*lines, f"Credits: {result.total_credits}", f"Can graduate: {'yes' if result.graduation_ready else 'no'}"]


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_audit(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for got, want in zip(lines, expected):
        if got != want:
            return {"correct": False, "reason": f"the answer has {got!r} where {want!r} belongs"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}: {lines}"}
    return {"correct": True, "reason": "the audit is right"}
