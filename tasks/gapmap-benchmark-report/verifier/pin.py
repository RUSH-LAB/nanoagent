"""pin_benchmark, the answer key: its input, and the data it pins, checked by hand. The expected output it
carries is never trusted: it must equal the rules applied to the pinned runs."""

from .checks import plain_rows, plain_runs, result, shape_problem
from .rules import min_runs_problem, report, runs_problem


def verify_input(value):
    problem = shape_problem(value)
    return result(False, problem) if problem else result(True, "input is valid")


def task_of(value):
    return (value.dataset, value.min_runs)


def described_task(value):
    return f"dataset {value.dataset.value} with min_runs {value.min_runs!r}"


def pin_problem(arguments, pin):
    """What is wrong with the answer key for the task ``arguments``, or None: the task's dataset and min_runs,
    well-formed runs, and an expected output equal to the rules' on them."""
    if task_of(pin) != task_of(arguments):
        return f"the answer key is for {described_task(pin)}, not {described_task(arguments)}"
    runs = plain_runs(pin.runs)
    problem = ("the log has no runs" if not runs else None) or runs_problem(runs) or min_runs_problem(pin.min_runs)
    if problem:
        return f"the pinned data is malformed: {problem}"
    if task_of(pin.expected) != task_of(pin):
        return "the answer key's expected output echoes another dataset or min_runs"
    if plain_rows(pin.expected.rows) != report(runs, pin.min_runs):
        return "the answer key's expected output disagrees with the rules applied to its own runs"
    return None


def verify_output(input_value, output_value, workspace):
    problem = pin_problem(input_value, output_value)
    if problem:
        return result(False, problem)
    return result(True, "the answer key is pinned", runs=len(output_value.runs), rows=len(output_value.expected.rows))
