from .checks import plain, report_problem, result, saved_problem


def verify_input(value):
    problem = report_problem(plain(value))
    return result(not problem, problem or "well formed printing plan")


def verify_output(input_value, output_value, workspace):
    given, made = plain(input_value), plain(output_value)
    problem = saved_problem(made, workspace)
    if given != made:
        problem = "save tool changed page assignments"
    return result(not problem, problem or "printing plan saved unchanged")
