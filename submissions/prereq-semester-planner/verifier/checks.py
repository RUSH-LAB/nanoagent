"""Checks shared by the tool verifiers. Pure functions of their arguments, worked out apart from the tools."""

from contract import Blocker

MAX_CREDITS = 30
MAX_COURSE_CREDITS = 12


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def catalog_problem(courses):
    codes = [course.code for course in courses]
    if not courses:
        return "courses must name at least one course"
    if any(not code.strip() for code in codes) or len(set(codes)) != len(codes):
        return "course codes must be unique and not blank"
    for course in courses:
        if not 1 <= course.credits <= MAX_COURSE_CREDITS:
            return f"{course.code}: credits must be 1 to {MAX_COURSE_CREDITS}"
        if len(set(course.prereqs)) != len(course.prereqs) or any(not code.strip() for code in course.prereqs):
            return f"{course.code}: prereqs must be non-blank codes, each once"
    return None


def cap_problem(max_credits):
    return None if 1 <= max_credits <= MAX_CREDITS else f"max_credits must be 1 to {MAX_CREDITS}"


def first_problem(*problems):
    return next((problem for problem in problems if problem), None)


def reachable(courses):
    """The codes that can ever be taken: passes over the catalog until no pass adds one."""
    done = set()
    grew = True
    while grew:
        grew = False
        for course in courses:
            if course.code not in done and all(prereq in done for prereq in course.prereqs):
                done.add(course.code)
                grew = True
    return done


def blocked(courses, max_credits):
    """(blocker, blamed codes in catalog order), or (None, [])."""
    codes = {course.code for course in courses}
    unknown = [course.code for course in courses if any(prereq not in codes for prereq in course.prereqs)]
    if unknown:
        return Blocker.UNKNOWN_PREREQUISITE, unknown
    over = [course.code for course in courses if course.credits > max_credits]
    if over:
        return Blocker.COURSE_OVER_CAP, over
    done = reachable(courses)
    stuck = [course.code for course in courses if course.code not in done]
    if stuck:
        return Blocker.CYCLE, stuck
    return None, []


def greedy_plan(courses, max_credits):
    """Each semester, every course whose prerequisites are in earlier semesters, in catalog order, while it fits."""
    plan, done, left = [], set(), list(courses)
    while left:
        taken, total = [], 0
        for course in left:
            if all(prereq in done for prereq in course.prereqs) and total + course.credits <= max_credits:
                taken.append(course.code)
                total += course.credits
        if not taken:
            break
        plan.append(taken)
        done.update(taken)
        left = [course for course in left if course.code not in done]
    return plan


def report(courses, max_credits, semesters):
    """The plan's credits and problems, as check_plan reports them."""
    catalog = {course.code: course for course in courses}
    where = {}
    for number, semester in enumerate(semesters, 1):
        for code in semester.courses:
            where.setdefault(code, []).append(number)
    credits = [sum(catalog[code].credits for code in semester.courses if code in catalog) for semester in semesters]
    later = len(semesters) + 1
    problems = {
        "unknown": [code for semester in semesters for code in semester.courses if code not in catalog],
        "repeated": [code for code in catalog if len(where.get(code, [])) > 1],
        "missing": [code for code in catalog if code not in where],
        "early": [
            course.code
            for course in courses
            if course.code in where
            and any(min(where.get(prereq, [later])) >= min(where[course.code]) for prereq in course.prereqs)
        ],
        "over_cap": [number for number, total in enumerate(credits, 1) if total > max_credits],
        "empty": [number for number, semester in enumerate(semesters, 1) if not semester.courses],
    }
    return credits, problems
