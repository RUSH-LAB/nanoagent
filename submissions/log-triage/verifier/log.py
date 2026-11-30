"""read_log: the log as the model is given it."""

from .checks import lines_problem, result


def verify_input(value):
    # case is an Enum member, so the only wrong value is one the type already refuses.
    return result(True, f"{value.case.value} is a case")


def verify_output(input_value, output_value, workspace):
    if output_value.case is not input_value.case:
        return result(False, f"the log is for {output_value.case.value}, not {input_value.case.value}")
    problem = lines_problem(output_value.lines, "the log")
    if problem:
        return result(False, problem)
    if output_value.count != len(output_value.lines):
        return result(False, f"the log says {output_value.count} lines but holds {len(output_value.lines)}")
    return result(True, f"{output_value.count} lines of log", lines=output_value.count)
