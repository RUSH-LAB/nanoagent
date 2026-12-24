"""The deterministic verifier: brute force over the rules, on contract instances. No model."""

from contract import Task, Tool

from .checks import repeated, result, saved_json
from .rules import MAX_SEED
from .task import key_problem, lock_verdict

TASKS = {Task.SOLVE_LOCKFILE: lock_verdict}


def verify_input(tool, value):
    if not 1 <= value.seed <= MAX_SEED:
        return result(False, f"seed must be 1 to {MAX_SEED}")
    if Tool(tool) is Tool.WRITE_LOCKFILE:
        twice = repeated([pin.package for pin in value.pins])
        if twice:
            return result(False, f"pinned more than once: {', '.join(twice)}")
    return result(True, "input is valid")


def verify_output(tool, input_value, output_value, workspace):
    if output_value.seed != input_value.seed:
        return result(False, "the output is for another seed")
    match Tool(tool):
        case Tool.PIN_REGISTRY:
            problem = key_problem(input_value.seed, output_value)
            return result(not problem, problem or "the answer key holds")
        case Tool.READ_REGISTRY:
            return result(bool(output_value.releases), "the registry has releases")
        case Tool.WRITE_LOCKFILE:
            saved = saved_json(workspace, output_value.path)
            return result(saved is not None, "saved" if saved is not None else "nothing was saved")


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
