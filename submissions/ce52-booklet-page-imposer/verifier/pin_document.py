from .checks import pin_problem, plain, result, task_problem


def verify_input(value):
    problem = task_problem(plain(value))
    return result(not problem, problem or "valid ordered document")


def verify_output(input_value, output_value, workspace):
    problem = pin_problem(plain(input_value), plain(output_value))
    return result(not problem, problem or "valid pinned document")
