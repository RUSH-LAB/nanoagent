"""report_grades: the call and the merged report it returns."""

from fractions import Fraction

from .checks import result, run_folder, sources_problem
from .rules import decimals, load


def verify_input(value):
    problem = sources_problem(value.task)
    if problem:
        return result(False, problem)
    named = [entry.student for entry in value.grades] + list(value.incomplete)
    if len(set(named)) != len(named):
        return result(False, "a student is named twice in one call")
    for entry in value.grades:
        if not decimals(entry.percent, 2):
            return result(False, f"{entry.student}: percent must be a decimal string with 2 decimals, not {entry.percent!r}")
        if not 0 <= Fraction(entry.percent) <= 100:
            return result(False, f"{entry.student}: percent must run from 0 to 100, not {entry.percent}")
    return result(True, "input is valid", reported=len(named))


def verify_output(input_value, output_value, workspace):
    _, students, _, problem = load(workspace, input_value.task.syllabus, input_value.task.gradebook)
    if problem:
        return result(False, problem)
    order = [student["student"] for student in students]
    report = output_value.report
    if output_value.path != f"{run_folder(report.run)}/grades.json":
        return result(False, f"the report path reads {output_value.path!r}, not this run's")
    covered = [entry.student for entry in report.grades] + list(report.incomplete)
    if output_value.covered != len(covered):
        return result(False, f"covered reads {output_value.covered}, but the report holds {len(covered)} students")
    if output_value.complete != (set(covered) == set(order)):
        return result(False, f"complete reads {output_value.complete}, which is not whether every student is covered")
    for entry in input_value.grades:
        if not any(held.student == entry.student and held.percent == entry.percent for held in report.grades):
            return result(False, f"{entry.student}'s grade is not in the merged report")
    return result(True, "the merged report holds this call", covered=output_value.covered)
