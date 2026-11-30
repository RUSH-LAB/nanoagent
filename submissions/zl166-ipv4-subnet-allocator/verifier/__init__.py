from contract import Task, Tool

from .checks import expected, problem, result


def verify_input(tool, value):
    Tool(tool)
    issue = problem(value)
    return result(issue is None, issue or "input is valid")


def verify_output(tool, input_value, output_value, workspace):
    Tool(tool)
    status, allocations = expected(input_value)
    valid = output_value.status == status and output_value.allocations == allocations
    return result(valid, "allocation is exact" if valid else "allocation differs from deterministic placement")


def verify_task(task, arguments, output, reference, workspace):
    Task(task)
    return verify_output("allocate_subnets", arguments, output, workspace)
