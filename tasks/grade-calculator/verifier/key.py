"""grade_all: the answer key, recomputed."""

from fractions import Fraction

from .checks import result, verify_sources_input
from .rules import decimals, expected, load

# grade_all, score_students and class_statistics all take the same (syllabus, gradebook)
# input, so they share its check. An assignment, not an aliased import: the dispatch looks
# this name up on the module, and a linter cannot see that use.
verify_input = verify_sources_input


def verify_output(input_value, output_value, workspace):
    syllabus, students, source, problem = load(workspace, input_value.syllabus, input_value.gradebook)
    if problem:
        return result(False, problem)
    if output_value.source_sha256 != source:
        return result(False, "source_sha256 is not the hash of the two source files")
    answers = expected(syllabus, students)
    order = [student["student"] for student in students]
    wanted = [name for name in order if not answers[name]["incomplete"]]
    if [entry.student for entry in output_value.grades] != wanted:
        return result(False, "the graded students are not the gradebook's complete students, in its order")
    for entry in output_value.grades:
        want = answers[entry.student]
        if not decimals(entry.percent, 2) or Fraction(entry.percent) != Fraction(want["percent"]):
            return result(False, f"{entry.student} reads {entry.percent}, not {want['percent']}")
        if entry.letter.value != want["letter"]:
            return result(False, f"{entry.student} reads {entry.letter.value}, not {want['letter']}")
    if list(output_value.incomplete) != [name for name in order if answers[name]["incomplete"]]:
        return result(False, "the incomplete students are not the gradebook's, in its order")
    return result(True, "the answer key follows the rules", graded=len(wanted))
