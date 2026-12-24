"""The catalog checks the tools share."""

from __future__ import annotations

from collections import deque

from contract import Course

MAX_CREDITS = 30
MAX_COURSE_CREDITS = 12


def check_catalog_shape(courses: list[Course]) -> None:
    codes = [course.code for course in courses]
    if not courses or any(not code.strip() for code in codes) or len(set(codes)) != len(codes):
        raise ValueError("courses must be at least one, with unique, non-blank codes")
    for course in courses:
        if not 1 <= course.credits <= MAX_COURSE_CREDITS:
            raise ValueError(f"{course.code}: credits must be 1 to {MAX_COURSE_CREDITS}")
        if len(set(course.prereqs)) != len(course.prereqs) or any(not code.strip() for code in course.prereqs):
            raise ValueError(f"{course.code}: prereqs must be non-blank codes, each once")


def check_cap(max_credits: int) -> None:
    if not 1 <= max_credits <= MAX_CREDITS:
        raise ValueError(f"max_credits must be 1 to {MAX_CREDITS}")


def never_ready(courses: list[Course]) -> set[str]:
    """The courses a prerequisite cycle keeps from ever being taken (Kahn's algorithm leaves them over)."""
    waiting = {course.code: len(course.prereqs) for course in courses}
    unlocks: dict[str, list[str]] = {course.code: [] for course in courses}
    for course in courses:
        for prereq in course.prereqs:
            unlocks[prereq].append(course.code)
    queue = deque(code for code, count in waiting.items() if count == 0)
    while queue:
        for code in unlocks[queue.popleft()]:
            waiting[code] -= 1
            if waiting[code] == 0:
                queue.append(code)
    return {code for code, count in waiting.items() if count > 0}
