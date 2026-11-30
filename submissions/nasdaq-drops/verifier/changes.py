from .checks import changes_problem, echo_problem, result, window_problem


def verify_input(value):
    problem = window_problem(value)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    symbols = [change.symbol for change in output_value.changes]
    problem = echo_problem(input_value, output_value) or changes_problem(output_value.changes, output_value.as_of)
    if not problem and not symbols:
        problem = "no stock is priced"
    if not problem and symbols != sorted(symbols):
        problem = "changes are not by symbol"
    if problem:
        return result(False, problem)
    return result(True, "every stock's change is its closes'", stocks=len(symbols))
