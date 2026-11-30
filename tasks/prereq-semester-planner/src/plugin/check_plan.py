from __future__ import annotations

from collections import Counter
from pathlib import Path

from contract import PlanCheckOutput, PlanInput
from plugin.catalog import check_cap, check_catalog_shape


def check_plan(request: PlanInput, workspace: Path) -> PlanCheckOutput:
    check_catalog_shape(request.courses)
    check_cap(request.max_credits)
    catalog = {course.code: course for course in request.courses}
    placed = [code for semester in request.semesters for code in semester.courses]
    counts = Counter(placed)
    taken_in: dict[str, int] = {}
    for number, semester in enumerate(request.semesters, 1):
        for code in semester.courses:
            taken_in.setdefault(code, number)
    credits = [sum(catalog[code].credits for code in s.courses if code in catalog) for s in request.semesters]
    early = [
        course.code
        for course in request.courses
        if course.code in taken_in
        and any(taken_in.get(prereq, len(request.semesters) + 1) >= taken_in[course.code] for prereq in course.prereqs)
    ]
    problems = {
        "unknown": [code for code in placed if code not in catalog],
        "repeated": [code for code in catalog if counts[code] > 1],
        "missing": [code for code in catalog if counts[code] == 0],
        "early": early,
        "over_cap": [number for number, total in enumerate(credits, 1) if total > request.max_credits],
        "empty": [number for number, s in enumerate(request.semesters, 1) if not s.courses],
    }
    return PlanCheckOutput(credits=credits, **problems, valid=not any(problems.values()))
