"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import booking, city_pair, trip_request
from .checks import result

TOOLS = {Tool.GET_TRIP_REQUEST: trip_request, Tool.LOOKUP_CITY_PAIR: city_pair, Tool.COMPUTE_FEDERAL_BOOKING: booking}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.BOOK_FEDERAL_FARE: booking.verify_task}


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
