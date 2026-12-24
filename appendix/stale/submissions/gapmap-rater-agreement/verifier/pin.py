"""pin_agreement, the answer key: its input, and the data it pins, checked by hand. The expected output it
carries is never trusted: it must equal the rules applied to the pinned table."""

from .checks import plain_gaps, plain_result, result, shape_problem
from .rules import agreement, ratings_problem, selection_problem


def verify_input(value):
    problem = shape_problem(value)
    return result(False, problem) if problem else result(True, "input is valid")


def task_of(value):
    return (value.dataset, list(value.raters))


def described_task(value):
    return f"dataset {value.dataset.value} with raters {', '.join(value.raters) or 'none'}"


def pin_problem(arguments, pin):
    """What is wrong with the answer key for the task ``arguments``, or None: the task's dataset and raters, a
    well-formed table, a valid selection, and an expected output equal to the rules' on them."""
    if task_of(pin) != task_of(arguments):
        return f"the answer key is for {described_task(pin)}, not {described_task(arguments)}"
    labels, raters, gaps = list(pin.labels), list(pin.table_raters), plain_gaps(pin.gaps)
    problem = (
        ("the table has no gaps" if not gaps else None)
        or ratings_problem(labels, raters, gaps)
        or selection_problem(raters, list(pin.raters))
    )
    if problem:
        return f"the pinned data is malformed: {problem}"
    if task_of(pin.expected) != task_of(pin):
        return "the answer key's expected output echoes another dataset or raters"
    if plain_result(pin.expected) != agreement(labels, gaps, list(pin.raters)):
        return "the answer key's expected output disagrees with the rules applied to its own table"
    return None


def verify_output(input_value, output_value, workspace):
    problem = pin_problem(input_value, output_value)
    if problem:
        return result(False, problem)
    return result(True, "the answer key is pinned", gaps=len(output_value.gaps), complete_gaps=output_value.expected.complete_gaps)
