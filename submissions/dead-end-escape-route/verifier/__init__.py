"""The deterministic verifier: each tool's checks live in its own module, on contract instances."""

from contract import Task, Tool

from . import action, episode, page, route, sitemap

TOOLS = {
    Tool.START_EPISODE: episode,
    Tool.OPEN_PAGE: page,
    Tool.TAKE_ACTION: action,
    Tool.MAP_SITE: sitemap,
}
# task -> its output's check, verify_task(arguments, output, reference, workspace)
TASKS = {Task.ESCAPE_DEAD_END: route.verify_task}


def verify_input(tool, value):
    return TOOLS[Tool(tool)].verify_input(value)


def verify_output(tool, input_value, output_value, workspace):
    return TOOLS[Tool(tool)].verify_output(input_value, output_value, workspace)


def verify_task(task, arguments, output, reference, workspace):
    return TASKS[Task(task)](arguments, output, reference, workspace)
