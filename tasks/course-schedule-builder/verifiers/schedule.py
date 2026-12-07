"""Course sections and schedule rules over the bundled catalog (data/catalog.json), a fixed snapshot."""

import itertools
from pathlib import Path

from contract import (
    CheckScheduleInput,
    CheckScheduleOutput,
    CourseInput,
    CourseOutput,
    FactsOutput,
    ScheduleInput,
    Section,
    SectionFact,
)

# The student's line read its bundled data/catalog.json here; a case's catalog is its term listing, which
# plan.use_listing reads and puts in CATALOG and SECTIONS before any rule runs.
CATALOG = {}
SECTIONS = {
    section["section_id"]: {**section, "course": course, "credits": entry["credits"]}
    for course, entry in CATALOG.items()
    for section in entry["sections"]
}


def _course(code):
    if code not in CATALOG:
        raise ValueError(f"no course {code!r} this term; offered: {', '.join(sorted(CATALOG))}")
    return CATALOG[code]


def clash(first, second):
    """Whether two sections meet on a shared day at overlapping times; back-to-back is no clash."""
    shared = set(first["days"]) & set(second["days"])
    return bool(shared) and first["start"] < second["end"] and second["start"] < first["end"]


def problems(section_ids, completed, max_credits):
    """Every rule the sections break together."""
    found = []
    unknown = [section_id for section_id in section_ids if section_id not in SECTIONS]
    if unknown:
        return [f"no section {section_id!r}" for section_id in unknown]
    chosen = [SECTIONS[section_id] for section_id in section_ids]
    courses = [section["course"] for section in chosen]
    found += [f"{course} is chosen twice" for course in sorted({c for c in courses if courses.count(c) > 1})]
    for section in chosen:
        missing = [p for p in CATALOG[section["course"]]["prereqs"] if p not in completed]
        if missing:
            found.append(f"{section['course']} needs {', '.join(missing)} first")
        if section["course"] in completed:
            found.append(f"{section['course']} is already completed")
    for first, second in itertools.combinations(chosen, 2):
        if clash(first, second):
            found.append(f"{first['section_id']} and {second['section_id']} meet at the same time")
    credits = sum(section["credits"] for section in chosen)
    if credits > max_credits:
        found.append(f"{credits} credits is over the {max_credits}-credit limit")
    return found


def list_sections(value: CourseInput, workspace: Path) -> CourseOutput:
    entry = _course(value.course)
    sections = [Section(**section) for section in entry["sections"]]
    return CourseOutput(course=value.course, title=entry["title"], credits=entry["credits"], prereqs=entry["prereqs"],
                        sections=sections)


def check_schedule(value: CheckScheduleInput, workspace: Path) -> CheckScheduleOutput:
    found = problems(value.section_ids, value.completed, value.max_credits)
    credits = sum(SECTIONS[s]["credits"] for s in value.section_ids if s in SECTIONS)
    return CheckScheduleOutput(valid=not found, credits=credits, problems=found)


def schedule_facts(value: ScheduleInput, workspace: Path) -> FactsOutput:
    entries = [_course(course) for course in value.courses]
    blocked = [c for c, e in zip(value.courses, entries) if any(p not in value.completed for p in e["prereqs"])]
    facts = [SectionFact(**{k: SECTIONS[s["section_id"]][k] for k in SectionFact.__dataclass_fields__})
             for entry in entries for s in entry["sections"]]
    example = []
    for choice in itertools.product(*[[s["section_id"] for s in entry["sections"]] for entry in entries]):
        if not problems(list(choice), value.completed, value.max_credits):
            example = list(choice)
            break
    return FactsOutput(feasible=bool(example), sections=facts, blocked=blocked, example=example)
