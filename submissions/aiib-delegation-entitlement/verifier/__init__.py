"""The deterministic verifier: each tool's checks live in its own module, on contract instances. An
unknown tool or task id is a failed verdict, never an exception: a verifier that raises leaves no verdict."""

from contract import Task, Tool

from . import delegation, itineraries, trip_request
from .checks import result

TOOLS = {
    Tool.GET_TRIP_REQUEST: trip_request,
    Tool.GET_ITINERARIES: itineraries,
    Tool.COMPUTE_DELEGATION_ENTITLEMENTS: delegation,
}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.ENTITLE_AIIB_DELEGATION: delegation.verify_task}


def verify_input(tool, value):
    try:
        module = TOOLS[Tool(tool)]
    except ValueError as error:
        return result(False, f"verifier-error: {error}")
    return module.verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    try:
        module = TOOLS[Tool(tool)]
    except ValueError as error:
        return result(False, f"verifier-error: {error}")
    return module.verify_output(input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    try:
        check = TASKS[Task(task)]
    except ValueError as error:
        return result(False, f"verifier-error: {error}")
    return check(arguments, output, reference, workspace)
