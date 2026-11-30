from .checks import blocked, cap_problem, catalog_problem, first_problem, result


def verify_input(value):
    problem = first_problem(catalog_problem(value.courses), cap_problem(value.max_credits))
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    blocker, blamed = blocked(input_value.courses, input_value.max_credits)
    if (output_value.blocker, output_value.courses) != (blocker, blamed):
        shown = blocker.value if blocker else "none"
        return result(False, f"the catalog's blocker is {shown}, blaming {blamed}", expected=blamed)
    return result(True, f"blocker: {blocker.value}" if blocker else "a plan exists", blamed=blamed)
