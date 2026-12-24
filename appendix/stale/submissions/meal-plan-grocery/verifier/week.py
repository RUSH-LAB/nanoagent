"""read_week: the week's meals and pantry."""

from .checks import result, week_input, week_problem

verify_input = week_input


def verify_output(input_value, output_value, workspace):
    if output_value.week != input_value.week:
        return result(False, f"read_week gave {output_value.week!r}, not {input_value.week!r}")
    problem = week_problem(output_value.meals, output_value.pantry)
    if problem:
        return result(False, problem)
    return result(True, "the week is read", meals=len(output_value.meals), pantry=len(output_value.pantry))
