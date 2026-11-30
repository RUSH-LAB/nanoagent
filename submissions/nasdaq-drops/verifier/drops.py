"""The screen_drops tool's checks and the find-drops task's: the drops are Nasdaq's, as the reference screened them."""

from .checks import drops_problem, echo_problem, result, window_problem


def verify_input(value):
    problem = window_problem(value)
    if not problem and not 0 < value.min_drop_percent < 100:
        problem = "min_drop_percent must be between 0 and 100"
    return result(False, problem) if problem else result(True, "input is valid")


def screen_problem(input_value, output_value):
    """What is wrong with a contract DropsOutput for the contract DropsInput ``input_value``, or None."""
    if output_value.min_drop_percent != input_value.min_drop_percent:
        return "min_drop_percent is not the drop asked for"
    return echo_problem(input_value, output_value) or drops_problem(output_value)


def verify_output(input_value, output_value, workspace):
    problem = screen_problem(input_value, output_value)
    if problem:
        return result(False, problem)
    return result(True, f"{len(output_value.drops)} stocks fell {input_value.min_drop_percent}% or more")


def verify_task(arguments, output, reference, workspace):
    """``output``: the agent's contract DropsOutput; ``reference``: screen_drops' for the same input."""
    problem = screen_problem(arguments, output)
    if problem:
        return result(False, problem)
    if output.drops == reference.drops:
        return result(True, f"the {len(output.drops)} drops are Nasdaq's", symbols=[d.symbol for d in output.drops])
    found = {change.symbol: change for change in output.drops}
    expected = {change.symbol: change for change in reference.drops}
    agreed = found.keys() & expected.keys()
    return result(
        False,
        "the drops are not the ones Nasdaq's closes give",
        score=sum(found[symbol] == expected[symbol] for symbol in agreed) / len(found.keys() | expected.keys()),
        missing=sorted(expected.keys() - found.keys()),
        extra=sorted(found.keys() - expected.keys()),
        differing=sorted(symbol for symbol in agreed if found[symbol] != expected[symbol]),
    )
