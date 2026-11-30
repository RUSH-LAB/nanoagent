"""Independent deterministic checks; no model and no imports of the tool implementation."""

from contract import Task, Tool

from .checks import check_input, check_output, result


def verify_input(tool, value):
    if tool != Tool.RECONCILE_LEDGER.value:
        return result(False, "Unknown tool")
    return check_input(value)


def verify_output(tool, input_value, output_value, workspace):
    if tool != Tool.RECONCILE_LEDGER.value:
        return result(False, "Unknown tool")
    return check_output(input_value, output_value)


def verify_task(task, arguments, output, reference, workspace):
    if task not in (Task.RECONCILE_LEDGER.value, Task.RECONCILE_LEDGER_LOCAL.value):
        return result(False, "Unknown task")
    return check_output(arguments, output)
