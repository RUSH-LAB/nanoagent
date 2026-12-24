"""Checks for the schedule tools and the build-schedule task. Pure functions of their arguments."""

import itertools
import re

from .checks import result

COURSE = re.compile(r"^[A-Z]{4} \d{3}$")
SECTION = re.compile(r"^[A-Z]{4} \d{3}-\d{3}$")
DAYS = re.compile(r"^M?T?W?R?F?$")
CLOCK = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _codes_problem(codes, what):
    bad = [code for code in codes if not COURSE.fullmatch(code)]
    if bad:
        return f"{what} holds malformed course codes: {', '.join(bad)}"
    if len(set(codes)) != len(codes):
        return f"{what} lists a course twice"
    return None


def _credits_problem(max_credits):
    return None if 1 <= max_credits <= 30 else "max_credits must be 1 to 30"


def _clash(first, second):
    return bool(set(first.days) & set(second.days)) and first.start < second.end and second.start < first.end


def _section_problem(section):
    if not SECTION.fullmatch(section.section_id):
        return f"malformed section id {section.section_id!r}"
    if not section.days or not DAYS.fullmatch(section.days):
        return f"{section.section_id} has malformed days {section.days!r}"
    if not CLOCK.fullmatch(section.start) or not CLOCK.fullmatch(section.end) or section.start >= section.end:
        return f"{section.section_id} has malformed times"
    return None


def verify_course_input(value):
    problem = None if COURSE.fullmatch(value.course) else f"malformed course code {value.course!r}"
    return result(problem is None, problem or "input is valid")


def verify_check_input(value):
    problem = _codes_problem(value.completed, "completed") or _credits_problem(value.max_credits)
    if problem is None and not value.section_ids:
        problem = "section_ids must not be empty"
    if problem is None and any(not SECTION.fullmatch(s) for s in value.section_ids):
        problem = "section_ids holds a malformed section id"
    return result(problem is None, problem or "input is valid")


def verify_schedule_input(value):
    problem = (_codes_problem(value.courses, "courses") or _codes_problem(value.completed, "completed")
               or _credits_problem(value.max_credits))
    if problem is None and not value.courses:
        problem = "courses must not be empty"
    return result(problem is None, problem or "input is valid")


def verify_course_output(input_value, output, workspace):
    if output.course != input_value.course:
        return result(False, f"the sections are for {output.course}, not {input_value.course}")
    if output.credits <= 0 or not output.title.strip() or not output.sections:
        return result(False, "a course needs a title, credits and at least one section")
    for section in output.sections:
        problem = _section_problem(section)
        if problem is None and not section.section_id.startswith(output.course + "-"):
            problem = f"{section.section_id} is not a section of {output.course}"
        if problem:
            return result(False, problem)
    ids = [section.section_id for section in output.sections]
    if len(set(ids)) != len(ids):
        return result(False, "a section is listed twice")
    return result(True, f"{len(ids)} sections of {output.course}")


def verify_check_output(input_value, output, workspace):
    if output.valid == bool(output.problems):
        return result(False, "valid must be true exactly when there are no problems")
    if output.credits < 0:
        return result(False, "credits must not be negative")
    if output.credits > input_value.max_credits and output.valid:
        return result(False, "a schedule over the credit limit cannot be valid")
    return result(True, "the check is consistent", problems=output.problems)


def verify_facts_output(input_value, output, workspace):
    courses = {fact.course for fact in output.sections}
    if courses != set(input_value.courses):
        return result(False, "the facts do not cover exactly the wanted courses")
    if output.feasible != bool(output.example):
        return result(False, "feasible must be true exactly when there is an example")
    return result(True, "the facts are consistent")


def _schedule_problems(arguments, chosen, facts):
    """Every rule a schedule of sections breaks, judged from the reference's facts."""
    known = {fact.section_id: fact for fact in facts.sections}
    unknown = [section_id for section_id in chosen if section_id not in known]
    if unknown:
        return [f"{', '.join(unknown)} is not a section of a wanted course"]
    found = []
    picked = [known[section_id] for section_id in chosen]
    courses = [fact.course for fact in picked]
    if len(set(courses)) != len(courses):
        found.append("a course has more than one section")
    if sorted(set(courses)) != sorted(arguments.courses):
        found.append(f"no section of {', '.join(sorted(set(arguments.courses) - set(courses)))}")
    found += [f"{course} has prerequisites not completed" for course in facts.blocked if course in courses]
    for first, second in itertools.combinations(picked, 2):
        if _clash(first, second):
            found.append(f"{first.section_id} and {second.section_id} meet at the same time")
    credits = sum(fact.credits for fact in picked)
    if credits > arguments.max_credits:
        found.append(f"{credits} credits is over the {arguments.max_credits}-credit limit")
    return found


def verify_build_schedule(arguments, output, reference, workspace):
    if reference is None:
        return result(False, "there are no reference facts to judge against")
    if not reference.feasible:
        if output.found or output.section_ids:
            return result(False, "no schedule satisfies every rule, but one was submitted", blocked=reference.blocked)
        return result(True, "correctly reports that no schedule fits", blocked=reference.blocked)
    if not output.found:
        return result(False, "a schedule exists, but none was found", example=reference.example)
    found = _schedule_problems(arguments, output.section_ids, reference)
    if found:
        return result(False, found[0], problems=found)
    return result(True, "every wanted course has one section, with no clash, no missing prerequisite and within the credit limit")
