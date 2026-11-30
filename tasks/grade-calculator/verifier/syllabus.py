"""read_syllabus, and the read-syllabus task's verdict."""

import json

from .checks import constraint, result, summary
from .rules import number, parse_syllabus, read_text, sha256_text


def verify_input(value):
    if not isinstance(value.syllabus, str) or not value.syllabus.strip():
        return result(False, "the syllabus is named by its path in the workspace")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    text, problem = read_text(workspace, input_value.syllabus)
    if problem:
        return result(False, problem)
    try:
        wanted, problem = parse_syllabus(json.loads(text))
    except (ValueError, RecursionError) as error:
        return result(False, f"{input_value.syllabus} is not JSON: {error}")
    if problem:
        return result(False, f"{input_value.syllabus}: {problem}")
    if output_value.source_sha256 != sha256_text(text):
        return result(False, "source_sha256 is not the sha256 of the syllabus file")
    given = output_value.syllabus
    if given.course != wanted["course"]:
        return result(False, f"the course reads {given.course!r}, but the file says {wanted['course']!r}")
    names = [entry.name for entry in given.categories]
    if names != [entry["name"] for entry in wanted["categories"]]:
        return result(False, f"the categories read {names}, not the file's order")
    for entry, want in zip(given.categories, wanted["categories"], strict=True):
        if number(entry.weight) != want["weight"] or entry.drop_lowest != want["drop_lowest"]:
            return result(False, f"{entry.name} reads weight {entry.weight} drop_lowest {entry.drop_lowest}, not the file's")
    if [(entry.letter.value, number(entry.minimum)) for entry in given.cutoffs] != wanted["cutoffs"]:
        return result(False, "the cutoffs are not the file's")
    if number(given.late_points_per_day) != wanted["late_points_per_day"] or number(given.late_points_max) != wanted["late_points_max"]:
        return result(False, "the late penalty is not the file's")
    return result(True, "the syllabus is the file's", course=given.course, categories=len(names))


def verify_task(arguments, output, reference, workspace):
    """The read-syllabus task: its one tool's output, checked again as the task's answer."""

    found = verify_output(arguments, output, workspace)
    entry = constraint("syllabus", "The syllabus is the file's, in its order", found["valid"], message=found["message"])
    if found["valid"]:
        return result(True, "The syllabus is read as the file states it.", constraints=[entry])
    return result(False, summary([entry]), score=0.0, constraints=[entry])
