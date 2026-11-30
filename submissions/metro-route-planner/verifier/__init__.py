"""The deterministic verifier: each tool's checks live in routes.py, on contract instances."""

from contract import Task, Tool

from . import routes

INPUTS = {
    Tool.LIST_STOPS: routes.verify_stops_input,
    Tool.NEIGHBORS: routes.verify_neighbors_input,
    Tool.ROUTE_MINUTES: routes.verify_check_input,
    Tool.SHORTEST_ROUTE: routes.verify_route_input,
}
OUTPUTS = {
    Tool.LIST_STOPS: routes.verify_stops_output,
    Tool.NEIGHBORS: routes.verify_neighbors_output,
    Tool.ROUTE_MINUTES: routes.verify_check_output,
    Tool.SHORTEST_ROUTE: routes.verify_shortest_output,
}


def _list_stops(arguments, output, reference, workspace):
    return routes.verify_stops_output(arguments, output, workspace)


# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {
    Task.LIST_STOPS: _list_stops,
    Task.PLAN_ROUTE: routes.verify_plan_route,
}


def verify_input(tool, value):
    return INPUTS[Tool(tool)](value)


def verify_output(tool, input_value, output_value, workspace):
    return OUTPUTS[Tool(tool)](input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
