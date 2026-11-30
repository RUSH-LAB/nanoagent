from contract import Task, Tool

from .checks import expected, problem, result


def verify_input(tool, value):
    Tool(tool)
    issue = problem(value)
    return result(issue is None, issue or "input is valid")


def verify_output(tool, input_value, output_value, workspace):
    Tool(tool)
    valid = output_value == expected(input_value)
    return result(valid, "repair is canonical" if valid else "repair differs from the canonical minimal edit")


def verify_task(task, arguments, output, reference, workspace):
    Task(task)
    return verify_output("repair_trace", arguments, output, workspace)
