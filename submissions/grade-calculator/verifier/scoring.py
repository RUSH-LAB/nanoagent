"""score_students: every category percentage recomputed from the source files."""

from fractions import Fraction
from pathlib import Path

from .checks import RECEIPT, read_json, result, run_folder, verify_sources_input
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
    if [entry.student for entry in output_value.students] != order:
        return result(False, "the students are not the gradebook's, in its order")
    for entry in output_value.students:
        want = answers[entry.student]
        if [score.name for score in entry.categories] != [category["name"] for category in syllabus["categories"]]:
            return result(False, f"{entry.student}: the categories are not the syllabus's, in its order")
        for score in entry.categories:
            wanted = want["categories"][score.name]
            if wanted["percent"] is None:
                if score.percent is not None:
                    return result(False, f"{entry.student}/{score.name} has no item, so its percent must be null")
            elif not decimals(score.percent, 6) or Fraction(score.percent) != Fraction(wanted["percent"]):
                return result(False, f"{entry.student}/{score.name} reads {score.percent}, not {wanted['percent']}")
            if sorted(score.dropped) != wanted["dropped"] or score.kept != wanted["kept"]:
                return result(False, f"{entry.student}/{score.name} drops {sorted(score.dropped)}, not {wanted['dropped']}")
        if entry.incomplete != want["incomplete"]:
            return result(False, f"{entry.student} is marked incomplete {entry.incomplete}, which is not what the gradebook says")
    receipt, problem = read_json(Path(workspace) / run_folder(output_value.run) / RECEIPT)
    if problem:
        return result(False, f"score_students left no receipt at {run_folder(output_value.run)}/{RECEIPT}: {problem}")
    if not isinstance(receipt, dict) or receipt.get("source_sha256") != source:
        return result(False, "the receipt does not record the source files it read")
    return result(True, "every category percentage is the rules'", students=len(order))
