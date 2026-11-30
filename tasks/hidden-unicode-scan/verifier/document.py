"""read_document's and document_record's checks: the case asked for, split into lines."""

from .checks import case_problem, lines_problem, result


def verify_input(value):
    problem = case_problem(value.case)
    if problem:
        return result(False, problem)
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    if output_value.case != input_value.case:
        return result(False, f"asked for case {input_value.case}, got case {output_value.case}")
    problem = lines_problem(output_value.lines)
    if problem:
        return result(False, problem)
    return result(True, "the document is well formed", lines=len(output_value.lines))
