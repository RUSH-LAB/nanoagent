"""The deterministic verifier: each tool's checks live in its own module, on contract instances. Every
entry point returns a verdict and never raises: an unknown tool or task id, an unexpected value, or a
malformed (even self-referencing) structure becomes a failed "verifier-error" verdict, because a verifier
that raises leaves the run with no verdict at all."""

from contract import Task, Tool

from . import audit, report
from .checks import result

TOOLS = {Tool.GET_EXPENSE_REPORT: report, Tool.COMPUTE_UC_AUDIT: audit}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.AUDIT_UC_EXPENSE_REPORT: audit.verify_task}


def verify_input(tool, value):
    try:
        return TOOLS[Tool(tool)].verify_input(value)
    except Exception as error:  # noqa: BLE001 - a verdict, never an exception
        return result(False, f"verifier-error: {error!r}")


def verify_output(tool, input_value, output_value, workspace):
    try:
        return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)
    except Exception as error:  # noqa: BLE001
        return result(False, f"verifier-error: {error!r}")


def verify_task(task, arguments, output, reference, workspace):
    try:
        return TASKS[Task(task)](arguments, output, reference, workspace)
    except Exception as error:  # noqa: BLE001
        return result(False, f"verifier-error: {error!r}")
