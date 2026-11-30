"""class_statistics: the spread of the grades the rules give."""

from fractions import Fraction

from .checks import result, verify_sources_input
from .rules import decimals, expected, load, round2

# grade_all, score_students and class_statistics all take the same (syllabus, gradebook)
# input, so they share its check. An assignment, not an aliased import: the dispatch looks
# this name up on the module, and a linter cannot see that use.
verify_input = verify_sources_input


def verify_output(input_value, output_value, workspace):
    syllabus, students, _, problem = load(workspace, input_value.syllabus, input_value.gradebook)
    if problem:
        return result(False, problem)
    answers = expected(syllabus, students)
    values = sorted(Fraction(entry["percent"]) for entry in answers.values() if not entry["incomplete"])
    if not values:
        return result(False, "no student has a grade, so there are no statistics")
    if output_value.students != len(values):
        return result(False, f"students reads {output_value.students}, not {len(values)}")
    middle, odd = divmod(len(values), 2)
    median = values[middle] if odd else (values[middle - 1] + values[middle]) / 2
    for name, want in (
        ("mean", sum(values, Fraction(0)) / len(values)),
        ("median", median),
        ("highest", values[-1]),
        ("lowest", values[0]),
    ):
        given = {"mean": output_value.mean, "median": output_value.median, "highest": output_value.highest, "lowest": output_value.lowest}[name]
        if not decimals(given, 2) or Fraction(given) != Fraction(round2(want)):
            return result(False, f"{name} reads {given}, not {round2(want)}")
    return result(True, "the statistics follow the grades", students=output_value.students)
