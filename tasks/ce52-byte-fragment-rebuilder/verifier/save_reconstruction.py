from .checks import plain, report_problem, result, saved_problem


def verify_input(value):
    problem = report_problem(plain(value))
    return result(not problem, problem or "well formed proposal")


def verify_output(input_value, output_value, workspace):
    given, output = plain(input_value), plain(output_value)
    problem = saved_problem(output, workspace)
    if given != output:
        problem = "save tool changed the proposal"
    return result(not problem, problem or "proposal and actual artifacts saved unchanged")
