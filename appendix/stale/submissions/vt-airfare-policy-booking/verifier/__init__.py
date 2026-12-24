"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

import json

from contract import Task, Tool

from . import booking, search, trip_request
from .checks import result

TOOLS = {Tool.GET_TRIP_REQUEST: trip_request, Tool.SEARCH_FROM_AIRPORTS: search, Tool.COMPUTE_COMPLIANT_BOOKING: booking}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.BOOK_VT_TRIP: booking.verify_task}


def plain_json(verdict):
    """The verdict, or a failed one when it holds anything json cannot serialise (a value that was never
    a contract instance echoed into details): NanoAgent refuses a verdict that is not plain JSON."""
    try:
        json.dumps(verdict)
    except (TypeError, ValueError) as error:
        return result(False, f"verifier-error: the verdict is not plain JSON ({error})")
    return verdict


def verify_input(tool, value):
    try:
        module = TOOLS[Tool(tool)]
    except ValueError as error:
        return result(False, f"verifier-error: {error}")
    return plain_json(module.verify_input(value))


def verify_output(tool, input_value, output_value, workspace):
    try:
        module = TOOLS[Tool(tool)]
    except ValueError as error:
        return result(False, f"verifier-error: {error}")
    return plain_json(module.verify_output(input_value, output_value, workspace))


def verify_task(task, arguments, output, reference, workspace):
    try:
        check = TASKS[Task(task)]
    except ValueError as error:
        return result(False, f"verifier-error: {error}")
    return plain_json(check(arguments, output, reference, workspace))
